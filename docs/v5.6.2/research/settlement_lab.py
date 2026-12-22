"""Offline settlement timing counterfactual. Run: python3 settlement_lab.py

All scenarios are synthetic. Integer KNC are exact here. For 60 one-minute
intake ticks, release matured transfers first, enqueue new requests, then
apply a per-tick start limit and prefunding test to each directional FIFO.
A start locks the gross price for exactly d ticks. The receiver may spend it
at the beginning of tick t+d. Closed-loop rows have two symmetric parties,
each buying real service from the other, with equal demand, funds and start
limits in each direction. One-way rows have a single payer. No netting,
credit, default, fees, refunds, decay, worker cost, real protocol or economic
eligibility is modeled. In particular, circular flows confer no verified
work or issuance rights. This is a funding diagnostic under perfect return
flows, not a monetary forecast.

Stop admissions at t=60, report the waiting queue and drain admitted transfers
only. Durations use tick boundaries. Wait statistics cover accepted jobs
only. Unserved work is censored. The 'maximum starts' formula is specific to
constant arrivals, symmetric directions, fixed latency and identical jobs.
Sponsor rows isolate a separate stylized 10 KNC workload at 1 job per minute.
"""
from collections import defaultdict, deque
import csv
from dataclasses import dataclass
from pathlib import Path

HORIZON = 60

@dataclass(frozen=True)
class Case:
    name: str
    reciprocal: bool
    total_knc: int
    delay_min: int
    expected: int
    demand_per_min: int = 10
    limit_per_min: int = 10
    price_knc: int = 12

CASES = (
    Case("return_1_min", True, 120, 1, 600),
    Case("return_10_min", True, 1200, 10, 600),
    Case("return_20_min", True, 1200, 20, 300),
    Case("return_20_more_funding", True, 2400, 20, 600),
    Case("capacity_6", True, 1200, 10, 360, limit_per_min=6),
    Case("capacity_6_more_funding", True, 2400, 10, 360, limit_per_min=6),
    Case("one_way_10_min", False, 1200, 10, 100),
    Case("one_way_1_min", False, 1200, 1, 100),
    Case("one_way_fully_funded", False, 7200, 10, 600),
    Case("sponsor_short", False, 300, 10, 30, 1, 1, 10),
    Case("sponsor_funded", False, 600, 10, 60, 1, 1, 10),
)

def check(condition, message):
    if not condition:
        raise AssertionError(message)

def run(case):
    lanes = 2 if case.reciprocal else 1
    d, price = case.delay_min, case.price_knc
    for value in (case.demand_per_min, case.limit_per_min, case.total_knc):
        check(value >= 0 and value % lanes == 0, "asymmetric lanes")
    check(price > 0 and d > 0, "positive price and delay required")
    demand = case.demand_per_min // lanes
    limit = case.limit_per_min // lanes
    per_lane = case.total_knc // lanes
    balance = [per_lane, per_lane if lanes == 2 else 0]
    queues = [deque() for _ in range(lanes)]
    due = defaultdict(list)
    waits = []
    peak_held = 0
    settled = 0
    settled_at_close = 0
    for minute in range(HORIZON + d):
        for receiver in due.pop(minute, ()):
            balance[receiver] += price
            settled += 1
        if minute == HORIZON:
            settled_at_close = settled
        if minute < HORIZON:
            for payer, queue in enumerate(queues):
                queue.extend([minute] * demand)
                starts = min(len(queue), limit, balance[payer] // price)
                for _ in range(starts):
                    waits.append(minute - queue.popleft())
                    balance[payer] -= price
                    due[minute + d].append(1 - payer)
        inflight = sum(len(values) for values in due.values())
        held = price * inflight
        peak_held = max(peak_held, held)
        check(min(balance) >= 0 and sum(balance) + held == case.total_knc,
              "cash conservation")
        check(len(waits) == settled + inflight, "job conservation")
        check(len(waits) + sum(map(len, queues)) ==
              min(minute+1, HORIZON) * case.demand_per_min, "queue conservation")
    check(not due and settled == case.expected, case.name)
    # Closed-form check: on a symmetric return lane each d-minute cycle
    # admits at most one batch of the lane's spendable budget.
    cycles, remainder = divmod(HORIZON, d)
    batch = per_lane // price
    rate = min(demand, limit)
    maximum = (cycles * min(batch, d * rate) + min(batch, remainder * rate)
               if case.reciprocal else min(batch, HORIZON * rate))
    check(settled == lanes * maximum, "closed-form count")
    waits.sort()
    p95 = waits[(95 * len(waits) + 99)//100 - 1] if waits else ""
    return dict(scenario=case.name, flow="reciprocal" if case.reciprocal else "one_way",
                minutes=HORIZON, offered_per_min=case.demand_per_min,
                capacity_per_min=case.limit_per_min, gross_price_knc=price,
                opening_total_knc=case.total_knc, lock_minutes=d,
                arrivals=HORIZON * case.demand_per_min, admitted=len(waits),
                settled_by_minute_60=settled_at_close, settled_after_drain_total=settled,
                waiting_at_close=sum(map(len, queues)), peak_held_knc=peak_held,
                accepted_p95_wait_min=p95,
                accepted_p95_arrival_to_settlement_min=p95+d if waits else "",
                final_a_knc=balance[0], final_b_knc=balance[1])

if __name__ == "__main__":
    rows = [run(case) for case in CASES]
    output = Path(__file__).with_suffix(".csv")
    with output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} synthetic scenarios passed. Results in {output.name}")
