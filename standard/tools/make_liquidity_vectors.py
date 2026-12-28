#!/usr/bin/env python3
"""Write the WWAP Liquidity test vectors: python3 standard/tools/make_liquidity_vectors.py

Every case changes one thing in an ordinary day, see calm(). All data is invented. The signatures are placeholders in an unknown suite.
"""
import copy
import json
import os

import wwap_liquidity as liquidity
from wwap_core import HERE, Refused, canonical, digest, raw_digest
from wwap_ledger import check_form
from wwap_liquidity import PARTS, group_label

SIGNED = [{"suite": "urn:example:form-only/1", "key_id": "k" + "0" * 32, "value": "AAAA"}]
def name(x): return raw_digest(("liquidity vector " + x).encode())
KEEPER = name("record keeper")


DAY = 86400
S, E = "2027-03-10T00:00:00Z", "2027-03-11T00:00:00Z"
def day(d, h=0, m=0, s=0): return "2027-{:02d}-{:02d}T{:02d}:{:02d}:{:02d}Z".format(*(((3, d) if d > 0 else (2, 28 + d))), h, m, s)
GROUP_NAMES = ["b1", "b2", "b3", "b4", "b5", "b6", "b7", "p1", "p2", "p3", "p4", "p5", "p7", "r1", "t1", "v1", "v2"] + ["s%d" % i for i in range(1, 7)]
LABELS = {g: group_label([name("group " + g)]) for g in GROUP_NAMES}


def policy(**k):
    p = {"type": "wwap.liquidity-policy", "version": 1, "policy_id": "vector-policy-daily", "issuer": name("policy issuer"), "asset_id": "test:credit", "exponent": 2,
         "record_keeper": KEEPER, "branch": "main", "cut_seconds": DAY, "window_cuts": 1, "maturity_seconds": DAY,
         "basket": [{"class": "check", "definition": name("check"), "weight_ppm": 1000000}, {"class": "review", "definition": name("review"), "weight_ppm": 2500000}],
         "grouping": name("grouping"), "required_sources": [{"issuer": KEEPER, "part": x} for x in sorted(PARTS)], "minimum_fee": "1",
         "price_rule": {"min_offers": 2, "min_trades": 3, "pair_cap": "20000000", "min_groups": {"buyer": 3, "provider": 3, "venue": 1}, "max_share_ppm": {"buyer": 500000, "provider": 500000, "venue": 1000000}},
         "limits": {"unknown_ppm": 10000, "contested_ppm": 50000, "unserved_ppm": 50000, "rationed_groups": 1, "idle_ppm": 500000, "idle_seconds": 30 * DAY},
         "bands": {"need_low_ppm": 950000, "need_high_ppm": 1050000, "price_low_ppm": 900000, "price_high_ppm": 1100000},
         "reference": [{"observation": name("reference %d" % d), "start": day(d), "end": day(d + 1), "stock_area": str(200000 * DAY), "turnover": "48000", "work_low": "40000000", "work_high": "40000000",
                        "price": {"numerator": "1200", "denominator": "1"}} for d in range(1, 8)],
         "issued_at": day(8, 12), "signatures": SIGNED}
    p.update(k)
    return p


def lot(group, cls, amount, a=day(9, 12), z=None, payee=None): return {"group": group, "payee": payee, "class": cls, "amount": str(amount), "from": a, "to": z}
def sale(n, buyer, provider, units=10, price=1200, **k):
    r = {"operation": name("sale %s" % n), "root": name("sale %s" % n), "item": "all", "buyer": buyer, "provider": provider, "venue": "v1", "payees": [], "class": "check", "units": str(units),
         "paid": str(units * price), "credited": "0", "fee": str(max(10, units)), "returned": "0", "funding": "own", "offers": "3", "state": "final", "final_at": day(9, 9)}
    r.update(k)
    return r
def want(n, buyer, cause, units=5, price=None, **k):
    r = {"need": "need-%s" % n, "buyer": buyer, "class": "check", "units": str(units), "cause": cause, "price": None if price is None else str(price), "since": day(10, 15)}
    r.update(k)
    return r
def room(p, offered, used, cls="check"): return {"provider": p, "class": cls, "offered": str(offered), "used": str(used)}


LOTS = [lot("b1", "free", 40000), lot("b2", "free", 40000), lot("b3", "free", 30000), lot("b4", "free", 10000), lot("p1", "free", 20000), lot("p2", "free", 10000), lot("p3", "free", 10000),
        lot("b1", "held", 24000, day(10, 8), None, "p1"), lot("b1", "outside", 24000, day(9), day(10, 8)), lot("p1", "bond", 24000), lot(None, "collector", 100000), lot("t1", "outside", 692000)]
def calm():
    """Closing: free 160000, held 24000, bond 24000. The held lot counts for 16 hours: average stock 160000 + 16000 + 24000 = 200000."""
    return {"type": "wwap.liquidity-input", "version": 1, "policy_digest": "", "start": S, "end": E, "supply": [{"at": day(1), "amount": "1000000"}],
            "sources": [{"part": x, "issuer": KEEPER, "after": "100", "to": "140", "records": "40", "complete_to": E, "digest": name("statement " + x)} for x in PARTS],
            "links": [], "balances": copy.deepcopy(LOTS), "sales": [sale(1, "b1", "p1"), sale(2, "b2", "p2"), sale(3, "b3", "p3"), sale(4, "b4", "p1")],
            "unserved": [], "capacity": [room("p1", 30, 20), room("p2", 15, 10), room("p3", 15, 10)], "history": [], "last": None}


POLICIES = {"daily": policy(), "three-cuts": policy(policy_id="vector-policy-three-cuts", window_cuts=3, issued_at=day(8)), "fast": policy(policy_id="vector-policy-fast", reference=[dict(r, turnover="480000") for r in policy()["reference"]]),
            "mixed-reference": policy(policy_id="vector-policy-mixed-reference", reference=[dict(r, **k) for r, k in zip(policy()["reference"], (
                {"stock_area": str(180000 * DAY), "turnover": "60000", "work_low": "38000000", "work_high": "41000000", "price": {"numerator": "1100", "denominator": "1"}},
                {"stock_area": str(220000 * DAY), "turnover": "300000", "work_low": "42000000", "work_high": "42000000", "price": {"numerator": "3700", "denominator": "3"}}, {}, {}, {}, {}, {}))]),
            "wide-reference": policy(policy_id="vector-policy-wide-reference", reference=[dict(r, work_low="32000000", work_high="50000000") for r in policy()["reference"]]),
            "two-keepers": policy(policy_id="vector-policy-two-keepers", required_sources=[{"issuer": i, "part": p} for p, i in sorted([(p, KEEPER) for p in PARTS if p != "capacity"] + [("balances", name("second keeper")), ("capacity", name("board"))])]),
            "no-tolerance": policy(policy_id="vector-policy-no-tolerance", limits=dict(policy()["limits"], unserved_ppm=0)),
            "two-payers": policy(policy_id="vector-policy-two-payers", limits=dict(policy()["limits"], rationed_groups=2)),
            "overlap": policy(policy_id="vector-policy-overlap", window_cuts=3, issued_at=day(8), reference=[dict(r, observation=name("late reference %d" % i), start=day(i + 2), end=day(i + 3)) for i, r in enumerate(policy()["reference"])]),
            "five-trades": policy(policy_id="vector-policy-five-trades", price_rule=dict(policy()["price_rule"], min_trades=5)),
            "cold": policy(policy_id="vector-policy-cold", reference=[]),
            "late": policy(policy_id="vector-policy-late", issued_at=day(10, 0, 0, 1)),
            "uncapped": policy(policy_id="vector-policy-uncapped", price_rule=dict(policy()["price_rule"], pair_cap="1000000000000", max_share_ppm={"buyer": 1000000, "provider": 1000000, "venue": 1000000}))}
CASES = []


def labelled(x):
    """The short names of this file become labels."""
    for r in x["balances"] or ():
        r["group"], r["payee"] = LABELS.get(r["group"]), LABELS.get(r["payee"])
    for r in x["sales"] or ():
        r["buyer"], r["provider"], r["venue"], r["payees"] = LABELS.get(r["buyer"]), LABELS.get(r["provider"]), LABELS.get(r["venue"]), sorted(LABELS[p] for p in r["payees"])
    for r in x["unserved"] or ():
        r["buyer"] = LABELS.get(r["buyer"])
    for r in x["capacity"] or ():
        r["provider"] = LABELS[r["provider"]]
    for r in x["history"]:
        r["buyers"] = sorted(LABELS[b] for b in r["buyers"])
        r["delivered"] = sorted(({**row, "provider": LABELS[row["provider"]]} for row in r["delivered"]), key=canonical)
    x["links"] = [sorted(LABELS[g] for g in pair) for pair in x["links"]]
    return x


def seal(x, p):
    for part in ("sources", "links") + PARTS:
        if x[part] is not None:
            x[part].sort(key=canonical)
    if not x["policy_digest"]:
        x["policy_digest"] = digest(POLICIES[p])
    return x
def case(cid, rules, note, change=None, p="daily", after=None, state=None):
    x = calm()
    if change:
        x = change(x) or x
    x = seal(labelled(x), p)
    if after:                      # a fault in the finished input
        after(x)
    CASES.append({"id": cid, "requirements": ["LQO-%03d" % r for r in rules], "note": note, "policy": p, "input": x})
    WANTED[cid] = state
WANTED = {}
# Worked out by hand from LQO-022: work of the cut times average stock of the reference, divided by work of the reference times average stock of the cut
NEED = {"calm-day": (1000000, 1000000),                       # 40 * 200000 / (40 * 200000)
        "need-exactly-at-the-band": (1050000, 1050000),       # 42 / 40
        "need-exactly-at-the-low-end": (950000, 950000),      # 38 / 40
        "need-just-below-one": (999999, 1000000),             # one unit more for one second, in 200000 * 86400
        "need-just-above-the-band": (1050000, 1050001),       # one unit less for one second
        "reference-with-a-wide-range": (800000, 1250000),     # 40 / 50 and 40 / 32
        "reference-periods-that-differ": (878048, 1047620),   # 40 * 180000 / (41 * 200000) and 40 * 220000 / (42 * 200000)
        "three-cuts": (950000, 1000000),                      # (40 + 38 + 36) / 120 and (40 + 44 + 36) / 120, average stock 200000
        "three-cuts-and-one-without-a-sale": (666666, 666667),       # (40 + 40) * 200000 / (40 * 600000)
        "class-that-stopped-for-lack-of-money": (1166666, 1166667),  # (40 + 52.5 + 47.5) * 200000 / (40 * 600000)
        "room-is-the-best-of-one-cut": (1166666, 1166667),
        "very-large-ratio": (10 ** 12, 10 ** 12)}
def ch(**k):
    def f(x): x.update(copy.deepcopy(k))
    return f
def add(part, *rows):
    def f(x): x[part] = x[part] + copy.deepcopy(list(rows))
    return f
def both(*fs):
    def f(x):
        for g in fs:
            g(x)
    return f
def move(src, dst, amount):
    """Move an amount between two lots, given as indexes, for the whole cut."""
    def f(x):
        b = x["balances"]
        b[src]["amount"], b[dst]["amount"] = str(int(b[src]["amount"]) - amount), str(int(b[dst]["amount"]) + amount)
        x["balances"] = [r for r in b if r["amount"] != "0"]
    return f
def reprice(*prices):
    def f(x):
        for r, v in zip(x["sales"], prices):
            r["paid"] = str(int(r["units"]) * v)
    return f
def one(part, i, **k):
    """Change one row of the input before it is sorted."""
    def f(x): x[part][i].update(k)
    return f


# p2 also buys in this market: one small purchase makes it a known buyer
BUYS = sale("p2 buys", "p2", "p3", 1)
MISSING = both(add("sales", BUYS), add("balances", lot("b2", "held", 2400, payee="p2")), one("balances", 1, amount="37600"))
FULL = [room("p1", 20, 20), room("p2", 10, 10), room("p3", 10, 10)]
def shave(n):
    def f(x): x["balances"][11]["amount"] = str(692000 - n)
    return f
def src(part, **k):
    def f(x): [r.update(k) for r in x["sources"] if r["part"] == part]
    return f
DELIVERED = (("p1", "check", 20), ("p2", "check", 10), ("p3", "check", 10))
def past(d, area=200000, low=None, buyers=("b1", "b2", "b3", "b4"), delivered=DELIVERED):
    """The low bound is the whole work when it is not given."""
    low = sum(n * {"check": 1000000, "review": 2500000}[c] for _, c, n in delivered) if low is None else low
    return {"input_digest": name("input %d" % d), "result_digest": name("result %d" % d), "start": day(d), "end": day(d + 1), "stock_area": str(area * DAY), "work_low": str(low), "buyers": list(buyers),
            "delivered": [{"provider": p, "class": c, "units": str(n)} for p, c, n in delivered]}
def rep(state, n, end=S): return ch(last={"input_digest": name("last input"), "result_digest": name("last result"), "end": end, "state": state, "streak": n})
def quick(x):
    x["balances"][3]["amount"] = "0"
    x["balances"] = [r for r in x["balances"] if r["amount"] != "0"] + [lot("p4", "outside", 10000)]
    x["unserved"] = [want(1, "b4", "funds", 300, 360000)]
def drained(x):
    x["balances"] = [lot("b1", "free", 1000), lot("b2", "free", 1000), lot("p1", "free", 1000), lot("p1", "bond", 24000), lot(None, "collector", 100000), lot("t1", "outside", 873000)]
    x["unserved"] = [want(1, "b1", "funds", 5, 5000), want(2, "b2", "funds", 5, 5000)]
def old(x):
    for q in x["balances"]:
        if q["class"] == "free":
            q["from"] = "2026-12-01T00:00:00Z"
def restful(x):
    for i in (0, 1, 2):
        x["balances"][i].update({"from": "2026-12-01T00:00:00Z", "amount": "80000"})
    x["balances"][11]["amount"] = "562000"
def half(x):
    x["balances"][0]["amount"] = x["balances"][1]["amount"] = "20000"
    x["balances"][11]["amount"] = "732000"
def ppm(area):
    """A free lot for some seconds changes the area by single units."""
    def f(x):
        x["balances"][11]["amount"] = str(692000 - 1)
        x["balances"] += [lot("b1", "free", 1, day(10), day(10, 0, 0, area)), lot("t1", "outside", 1, day(10, 0, 0, area))]
    return f
def exact105(x): x["sales"].append(sale(5, "b2", "p3", 2))
def broke(x): x["unserved"] = [want(1, "b4", "funds", 10, 12000)]


def make_cases():
    case("calm-day", [16, 18, 20, 22, 23, 26], "Average stock 200000 and work 40 units, as in the reference. Both ratios are exactly one.", state="IN_BAND")
    case("cold-start", [24, 26], "The books balance and nothing was sold. No reference exists. The answer is UNKNOWN and not a shortage.", ch(sales=[], capacity=[]), "cold", state="UNKNOWN")
    case("one-need-many-records", [17], "One purchase bought two child jobs and paid a rights holder. Only the purchase counts, once.",
         both(add("sales", sale("1a", "p1", "p2", 4, root=name("sale 1")), sale("1b", "p1", "p3", 4, root=name("sale 1"))), one("sales", 0, payees=["r1"])), state="IN_BAND")
    case("two-invoices-for-one-item", [17, 24], "Two different rows claim the same delivered item. Neither counts and the cut stops.", add("sales", sale(1, "b1", "p1", 5)), state="UNKNOWN")
    case("sponsored-purchases", [17], "A programme paid for two of six purchases. They are shown and not counted.",
         add("sales", sale(5, "b5", "p2", 10, 1000, funding="sponsored"), sale(6, "b6", "p3", 10, 1000, funding="sponsored")), state="IN_BAND")
    case("refund-of-one-item", [17, 18], "An order with two items. One was refunded in full, the other keeps its price.",
         lambda x: x["sales"].__setitem__(0, sale(1, "b1", "p1", item="a", units=10)) or x["sales"].append(sale(1, "b1", "p1", item="b", units=6, returned="7200")))
    case("fee-at-the-minimum", [17], "Two more units kept a fee of 2, and the policy asks for 1 for each reference unit.", add("sales", sale(5, "b2", "p2", 2, fee="2")), state="IN_BAND")
    case("fee-below-the-minimum", [17], "Two more units kept a fee of 1.", add("sales", sale(5, "b2", "p2", 2, fee="1")), state="IN_BAND")
    case("large-invented-sale-with-a-small-fee", [17, 25], "Two hidden names report a sale of 1000000 units and pay the fee of a small one. The shortage of b4 stays visible.",
         both(broke, move(3, 4, 9000), add("sales", sale(5, "s1", "s2", 1000000, 1200, fee="10", venue=None))), state="DISTRIBUTION_REVIEW")
    case("fee-by-weight", [17], "Four reviews weigh 10 reference units. A fee of 9 is too low.", add("sales", sale(5, "b2", "p2", 4, fee="9", **{"class": "review"})))
    case("funding-not-known", [17, 24], "Nobody can say who paid for one purchase. It counts as unknown and not as own money.", add("sales", sale(5, "b2", "p2", 10, funding="unknown")), state="UNKNOWN")
    case("refund-without-an-item", [17], "The refund cannot be assigned. The row is left out until it can.", one("sales", 0, returned=None))
    case("credit-takes-the-whole-price", [17], "The buyer got everything back as a credit.", add("sales", sale(5, "b2", "p2", 10, credited="12000")), state="IN_BAND")
    case("cancellation-fee", [17], "A fee was kept and no unit was delivered.", add("sales", sale(5, "b2", "p2", 0, paid="900")), state="IN_BAND")
    case("class-outside-the-basket", [17, 21], "A sale, a need and room in a class that the policy does not name. They change nothing.",
         both(add("sales", sale(5, "b2", "p2", 10, **{"class": "transport"})), add("unserved", want(1, "b1", "funds", 50, 90000, **{"class": "transport"})), add("capacity", room("p2", 99, 0, "transport"))), state="IN_BAND")
    case("contested-sales", [17, 24], "Ten of forty units have an unknown outcome. That is above the limit of 5 percent.", one("sales", 3, state="contested", final_at=None), state="UNKNOWN")
    case("contested-sale-with-a-small-fee", [17, 24], "One disputed sale of 1000000 units has a fee of 10. It is shown and stops nothing.", add("sales", sale(5, "s1", "s2", 1000000, fee="10", state="contested", final_at=None)), state="IN_BAND")
    case("open-orders-are-normal", [17], "An open order does not count yet and is not a stop.", add("sales", sale(5, "b2", "p3", 10, state="open", final_at=None)), state="IN_BAND")
    case("maturity-edges", [17], "Four more sales mature one second before the cut, at its first second, at its last second and at its end. Only the middle two count, so the work is 46 units.",
         add("sales", sale(5, "b2", "p2", 1, final_at=day(8, 23, 59, 59)), sale(6, "b2", "p2", 2, final_at=day(9)), sale(7, "b2", "p2", 4, final_at=day(9, 23, 59, 59)), sale(8, "b2", "p2", 8, final_at=day(10))))
    case("bond-counted-twice", [16, 24], "The same 24000 appear as a bond and as an escrow. The sum is above the supply.", add("balances", lot("p1", "held", 24000, payee="p1")), state="UNKNOWN")
    case("rounding-at-the-limit", [16], "Eleven lots are active in every second, so at most ten units can be lost by rounding.", shave(10), state="IN_BAND")
    case("rounding-above-the-limit", [16], "Eleven units are missing among eleven lots.", shave(11), state="UNKNOWN")
    case("one-hour-counted-twice", [16], "A lot is in two classes from 08:00 to 09:00. Both ends of the cut balance and the cut still fails.", one("balances", 8, to=day(10, 9)), state="UNKNOWN")
    case("supply-changes-at-noon", [12, 16], "5000 units are created at 12:00 and go to a public pot.",
         both(add("balances", lot(None, "collector", 5000, day(10, 12))), lambda x: x["supply"].append({"at": day(10, 12), "amount": "1005000"})), state="IN_BAND")
    case("no-room", [21, 25, 26], "Providers are full and 20 units found no provider. More money would add nothing.",
         ch(capacity=FULL, unserved=[want(1, "b1", "capacity", 12, 14400), want(2, "b2", "capacity", 8, None)]), state="CAPACITY_REVIEW")
    case("no-room-for-invented-names", [21, 25], "The same requests come from two names that never bought anything. They are reported as newcomers and raise no review.",
         ch(capacity=FULL, unserved=[want(1, "s1", "capacity", 12, 14400), want(2, None, "capacity", 8, None)]), state="IN_BAND")
    case("no-room-for-one-buyer", [25], "The policy asks for two buyers before it speaks of a lack of room.", ch(capacity=FULL, unserved=[want(1, "b1", "capacity", 12, 14400)]), "two-payers", state="IN_BAND")
    case("invented-room", [21, 25], "A name that has delivered nothing claims room for 1000000 units, and p1 claims 1000 of which it delivered 20. Together that is room for 20 units. 80 units are missing.",
         ch(capacity=[room("s1", 1000000, 0), room("p1", 1020, 20), room("p2", 10, 10), room("p3", 10, 10)], unserved=[want(1, "b1", "capacity", 100, None)]), state="CAPACITY_REVIEW")
    case("receipts-on-hold", [21, 25, 26], "p2 wants to buy for 12000 and has 10000. Another 2400 are on their way to it in an order that is not final.", both(ch(unserved=[want(1, "p2", "funds", 10, 12000)]), MISSING), state="TIMING_REVIEW")
    case("one-way-market", [21, 25, 26], "b4 has spent its money. The providers hold it. Enough money exists and none of it is on its way to b4.",
         both(broke, move(3, 4, 9000)), state="DISTRIBUTION_REVIEW")
    case("payer-that-never-bought", [21, 25], "The same bill comes from a name without a purchase. It is only reported.", both(ch(unserved=[want(1, "s1", "funds", 10, 12000)]), move(3, 4, 9000)), state="IN_BAND")
    case("payer-that-bought-earlier", [15, 21, 25], "b5 bought nothing today. It stands among the buyers of an earlier cut, so its bill counts.",
         ch(unserved=[want(1, "b5", "funds", 10, 12000)], history=[past(8, buyers=["b1", "b5"]), past(9)]), "three-cuts", state="DISTRIBUTION_REVIEW")
    case("one-surplus-does-not-fill-another-purse", [21], "b1 can pay its bill of 12000 four times. b4 lacks 2000. The shortage is 2000 and not zero.", ch(unserved=[want(1, "b1", "funds", 5, 6000), want(2, "b4", "funds", 10, 12000)]), state="DISTRIBUTION_REVIEW")
    case("several-bills-of-one-buyer", [21], "Two bills of b4 are 12000 together. It has 10000, enough for each of them alone.", ch(unserved=[want(1, "b4", "funds", 5, 6000), want(2, "b4", "funds", 5, 6000)]), state="DISTRIBUTION_REVIEW")
    case("money-came-later-that-day", [21, 25], "b1 was refused for lack of money and has enough at the end of the cut. Nothing is short and nothing waits on hold, so no review fits.", ch(unserved=[want(1, "b1", "funds", 5, 6000)]), state="MIXED")
    case("money-that-turns-over", [21, 25, 26], "b4 has nothing and bills of 360000. The others hold 150000 free. In the reference the stock was spent 2.4 times a cut, so that is enough.", quick, "fast", state="DISTRIBUTION_REVIEW")
    case("receipts-that-turn-over", [21, 25, 26], "p2 lacks 5000 and 2400 are on their way to it. At 2.4 times a cut they cover 5760.", both(ch(unserved=[want(1, "p2", "funds", 10, 15000)]), MISSING), "fast", state="TIMING_REVIEW")
    case("some-room-left", [21], "Twelve units found no provider and five free units existed elsewhere at that time. Seven units count as lack of room.", ch(capacity=[room("p1", 25, 20)], unserved=[want(1, "b1", "capacity", 12, 14400)]), state="CAPACITY_REVIEW")
    review = {"class": "review"}
    reviewed = [past(8, delivered=DELIVERED + (("p2", "review", 4), ("p3", "review", 1))), past(9, delivered=DELIVERED + (("p2", "review", 3),))]
    case("class-that-stopped-for-lack-of-money", [15, 21, 25], "Nobody bought a review today. b4 wanted 4 and lacks 2000. p2 delivered 4 reviews on one day and 3 on another, so its room is 4. That is work of 10 units among 50.",
         ch(unserved=[want(1, "b4", "funds", 4, 12000, **review)], capacity=[room("p1", 30, 20), room("p2", 50, 0, "review")], history=reviewed), "three-cuts", state="DISTRIBUTION_REVIEW")
    case("class-that-stopped-without-a-history", [21, 25], "The same day under a policy with one cut. No delivery backs the room for reviews, so no shortage of money shows.",
         ch(unserved=[want(1, "b4", "funds", 4, 12000, **review)], capacity=[room("p1", 30, 20), room("p2", 50, 0, "review")]), state="IN_BAND")
    case("room-is-the-best-of-one-cut", [15, 21, 25], "b1 found nobody for 9 reviews. p2 offered 50 and p3 offered 50. The most that they delivered on one day is 4 and 1, so 4 are missing. On all days together they delivered 8.",
         ch(unserved=[want(1, "b1", "capacity", 9, None, **review)], capacity=[room("p2", 50, 0, "review"), room("p3", 50, 0, "review")], history=reviewed), "three-cuts", state="CAPACITY_REVIEW")
    case("market-that-stands-still", [21, 24, 25], "Nothing was sold today, and b4 lacks 2000 for 10 units. Without a price the state is UNKNOWN. The finding still names the lack of money.",
         ch(sales=[], unserved=[want(1, "b4", "funds", 10, 12000)], capacity=[room("p1", 30, 0)], history=[past(8), past(9)]), "three-cuts", state="UNKNOWN")
    case("own-escrow-is-not-a-receipt", [21], "p2 has 2400 on hold in an order that pays p2 itself. This is not money on its way to it.",
         both(ch(unserved=[want(1, "p2", "funds", 10, 12000)]), add("sales", BUYS), add("balances", lot("p2", "held", 2400, payee="p2")), one("balances", 1, amount="37600")), state="DISTRIBUTION_REVIEW")
    case("hold-that-is-not-confirmed", [12, 21], "The same 2400 are on hold in an order that the seller has not confirmed. Its payee is null and it covers nothing.",
         both(ch(unserved=[want(1, "p2", "funds", 10, 12000)]), add("sales", BUYS), add("balances", lot("b2", "held", 2400)), one("balances", 1, amount="37600")), state="DISTRIBUTION_REVIEW")
    case("one-short-payer-of-two", [25], "The policy asks for two payers before it speaks of a shortage.", broke, "two-payers", state="IN_BAND")
    case("small-shortage", [25], "Two units for lack of money and two for lack of room, each below 5 percent of the 44 units asked for.",
         ch(unserved=[want(1, "b4", "funds", 2, 24000), want(2, "b1", "capacity", 2, None)], capacity=[room("p1", 20, 20)]), state="IN_BAND")
    case("small-shortage-with-room", [25], "Two units for lack of money and enough room. 4.8 percent is below the limit.", ch(unserved=[want(1, "b4", "funds", 2, 24000)]), state="IN_BAND")
    case("needs-for-other-reasons", [21], "A price that was too high and a reason that nobody named are reported. They raise no review.", ch(unserved=[want(1, "b1", "price", 5, 9000), want(2, "b2", "other", 5)]), state="IN_BAND")
    case("tight", [21, 22, 25, 26], "Average stock 27000 for the usual work, prices 15 percent lower, and what others hold does not cover the bills.", both(drained, reprice(1020, 1020, 1020, 1020)), state="TIGHT_REVIEW")
    case("tight-signals-and-resting-money", [25, 26], "The same signals, but the free money has not moved for 30 days. The findings disagree.", both(drained, old, reprice(1020, 1020, 1020, 1020)), state="MIXED")
    case("loose", [16, 25, 26], "Most free money has not moved for 30 days, each unit of work has more money behind it, and prices are 20 percent higher.", both(restful, reprice(1440, 1440, 1440, 1440)), state="LOOSE_REVIEW")
    case("loose-signals-and-a-refused-payer", [25, 26], "The same signals, and one payer cannot pay. Resting money elsewhere is not an abundance.",
         both(restful, reprice(1440, 1440, 1440, 1440), ch(unserved=[want(1, "b4", "funds", 10, 14400)])), state="DISTRIBUTION_REVIEW")
    case("loose-signals-and-a-very-large-bill", [25, 26], "One payer cannot pay a bill that all money of the market would not cover. This is not an abundance either.",
         both(restful, reprice(1440, 1440, 1440, 1440), ch(unserved=[want(1, "b4", "funds", 10, 90000000)])), state="MIXED")
    case("high-need-and-high-price", [23, 26], "Two signals in opposite directions. No review is raised.", both(half, reprice(1440, 1440, 1440, 1440)), state="MIXED")
    case("cheaper-software", [22, 26], "The price halves and the same balances serve the same work. The need ratio stays at one.", reprice(600, 600, 600, 600), state="MIXED")
    case("trade-both-ways", [18, 22, 25], "p2 also sells to b2. The low bound leaves both sales out, and the range of the need ratio shows it.", add("sales", sale(5, "p2", "b2", 10)))
    case("related-parties", [17], "The seller itself, a payee that is the buyer, and two groups that share a treasury.",
         both(ch(links=[["b7", "p2"]]), add("sales", sale(5, "p1", "p1"), sale(6, "r1", "p1", payees=["r1"]), sale(7, "b7", "p2"))), state="IN_BAND")
    case("buyer-linked-to-a-payee", [17], "The buyer shares a treasury with a payee who is not the seller.", both(ch(links=[["b2", "r1"]]), add("sales", sale(5, "b2", "p2", payees=["r1"]))), state="IN_BAND")
    case("hidden-common-control", [17, 19], "b7 and p7 belong together and nobody told the observer. They count. The observation cannot detect this.", add("sales", sale(5, "b7", "p7", 10, 1200)))
    case("two-buyers", [19, 24, 30], "Too few buyers. There is no price, the state is UNKNOWN, and the numbers stay private.", ch(sales=[sale(1, "b1", "p1"), sale(2, "b2", "p2"), sale(3, "b2", "p3")]), state="UNKNOWN")
    case("two-providers", [30], "Too few providers. The numbers stay private.", ch(sales=[sale(1, "b1", "p1"), sale(2, "b2", "p2"), sale(3, "b3", "p2")]), state="UNKNOWN")
    case("one-large-buyer", [19, 24], "b1 bought 60 of 90 units, above the limit of one half.", one("sales", 0, units="60", paid="72000", fee="60"), state="UNKNOWN")
    case("take-it-or-leave-it-tariff", [19], "The sales count as work. With one offer each they say nothing about a price.", lambda x: [r.update(offers="1") for r in x["sales"]] and None, state="UNKNOWN")
    case("sale-without-a-known-venue", [19], "The sale at 5000 counts as work. It is not price evidence.", add("sales", sale(5, "b5", "p2", 10, 5000, venue=None)))
    case("range-set-by-one-provider", [20], "p1 has the two cheapest sales, to two buyers. The price is 1100, and without p1 it is 1300. No single buyer moves it above 1100.",
         both(reprice(1000, 1000, 1300, 1300), one("sales", 1, provider="p1"), one("sales", 2, provider="p2"), one("sales", 3, provider="p3"), add("sales", sale(5, "b5", "p4", 10, 1100))))
    case("range-set-by-one-venue", [20], "Venue v2 has the two cheapest sales. Without it the price is 1300.",
         both(reprice(1000, 1000, 1300, 1300), one("sales", 0, venue="v2"), one("sales", 1, venue="v2"), add("sales", sale(5, "b5", "p4", 10, 1100))))
    pair = [sale(1, "b1", "p1", 45, 900), sale(2, "b1", "p1", 45, 900), sale(3, "b2", "p2", 30, 1200), sale(4, "b3", "p3", 30, 1200), sale(5, "b4", "p4", 30, 1300), sale(6, "b5", "p5", 30, 1300)]
    case("median-with-a-cap", [20], "b1 and p1 traded 90 units at 900. With a cap of 20 units for one pair the price is 1200.", ch(sales=pair))
    case("median-without-a-cap", [20], "The same sales without a cap on pairs. One pair sets the price.", ch(sales=pair), "uncapped")
    case("median-half-weight-and-ties", [20], "Four pairs of equal weight at 1000, 1100, 1300 and 1300. Half of the weight is reached at 1100.", reprice(1000, 1100, 1300, 1300))
    case("fractional-prices", [4, 20, 23], "Prices such as 8401 for 7 units stay exact fractions, and weights of 2.5 are applied.",
         ch(sales=[sale(1, "b1", "p1", 7, paid="8401"), sale(2, "b2", "p2", 9, paid="10700", returned="13"), sale(3, "b3", "p3", 3, paid="9001", credited="2", **{"class": "review"}), sale(4, "b4", "p4", 11, paid="13201", fee="11")]))
    case("need-just-below-one", [22, 25], "One unit was free for one second more than in the reference. The range is 999999 to 1000000.", ppm(1), state="IN_BAND")
    case("need-exactly-at-the-band", [22, 25], "Work of 42 instead of 40 units. The ratio is exactly 1050000, and the band includes its ends.", exact105, state="IN_BAND")
    case("need-just-above-the-band", [22, 25], "The same with one unit of money less for one second. The range is 1050000 to 1050001. It is neither above nor inside.",
         both(exact105, lambda x: x.update(balances=[r for r in x["balances"] if not (r["group"] == "b1" and r["class"] == "free")] + [lot("b1", "free", 39999), lot("b1", "free", 1, day(10, 0, 0, 1)), lot("t1", "outside", 1, z=day(10, 0, 0, 1))])), state="MIXED")
    case("reference-with-a-wide-range", [22, 25], "The work of the reference lies between 32 and 50 units, and the cut has 40. The ratio lies between 0.8 and 1.25.", None, "wide-reference", state="MIXED")
    case("no-money-in-the-market", [22, 24], "Free, held and bond are zero in the whole cut. The ratio has no value. That differs from missing books.", ch(balances=[lot("t1", "outside", 1000000)]), state="UNKNOWN")
    case("no-qualified-work", [22, 24], "Measured zero work. The cut stops and does not report a falling need.", ch(sales=[]), state="UNKNOWN")
    case("very-large-ratio", [4, 22], "The need ratio is above a million times the reference and is written as 1000000000000.",
         ch(balances=[lot("b1", "free", 1, day(10, 23, 59, 59)), lot("t1", "outside", 1, z=day(10, 23, 59, 59)), lot("t1", "outside", 999999)]))
    case("requests-not-available", [6, 11, 24], "The array is null. Nobody asked is a different statement from nobody knows.", ch(unserved=None), state="UNKNOWN")
    case("room-not-available", [6, 11, 24], "No provider said how much room it has.", ch(capacity=None), state="UNKNOWN")
    case("books-not-available", [11, 12, 24], "Without balances the supply is empty as well.", ch(balances=None, supply=[]), state="UNKNOWN")
    case("gap-in-the-books", [11, 24], "39 of 40 numbered records arrived. The balances are not used although they balance.", src("balances", records="39"), state="UNKNOWN")
    keepers = lambda gap: lambda x: x["sources"].append(dict(x["sources"][0], issuer=name("second keeper"), records=str(40 - gap))) or [r.update(issuer=name("board")) for r in x["sources"] if r["part"] == "capacity"] and None
    case("two-keepers", [11], "Two sources share the balances, and a board reports the capacity.", keepers(0), "two-keepers", state="IN_BAND")
    case("gap-at-one-of-two-keepers", [11, 24], "One of the two sources has a gap.", keepers(1), "two-keepers", state="UNKNOWN")
    case("source-with-nothing-new", [11], "The source of the sales signed no new record, and says that this is complete.", src("sales", to="100", records="0"), state="IN_BAND")
    case("source-stops-early", [11, 24], "The sales are complete up to one second before the end.", src("sales", complete_to=day(10, 23, 59, 59)), state="UNKNOWN")
    case("source-missing", [11, 24], "Rows of requests are there, and nobody says that they are all.", lambda x: x.update(sources=[r for r in x["sources"] if r["part"] != "unserved"]), state="UNKNOWN")
    case("owners-unknown-at-the-limit", [24], "Exactly 1 percent has no known owner. The limit allows it.", both(add("balances", lot(None, "unknown", 10000)), shave(10000)), state="IN_BAND")
    case("owners-unknown-above-the-limit", [24], "One unit more.", both(add("balances", lot(None, "unknown", 10001)), shave(10001)), state="UNKNOWN")
    case("one-lot-does-not-round", [16], "A single lot cannot lose a unit to another one.", ch(balances=[lot("b1", "free", 999999)]), state="UNKNOWN")
    case("supply-from-the-first-second", [12], "The supply begins exactly with the cut.", lambda x: x["supply"][0].update(at=S), state="IN_BAND")
    case("provider-unknown", [17, 24], "One of five purchases has no known provider.", add("sales", sale(5, "b2", None)), state="UNKNOWN")
    case("two-offers-are-enough", [19], "Every buyer could choose between exactly two offers.", lambda x: [r.update(offers="2") for r in x["sales"]] and None, state="IN_BAND")
    case("poor-and-no-room", [25], "The policy tolerates no unmet need. b4 lacks money, but no provider has room for it, so money alone would change nothing.", ch(capacity=FULL, unserved=[want(1, "b4", "funds", 10, 12000)]), "no-tolerance")
    case("room-was-there", [21, 25], "Five units found no provider, and ten free units existed at that time. Nothing counts as lack of room.", ch(unserved=[want(1, "b1", "capacity", 5, None)]), state="IN_BAND")
    case("idle-exactly-at-the-limit", [25], "Half of the free money has not moved for 30 days.", both(one("balances", 0, **{"from": day(-20)}), one("balances", 1, **{"from": day(-20)})), state="MIXED")
    case("idle-for-exactly-30-days", [5, 16, 25], "The free lots of b1 and b2 begin exactly 30 days before the end. They are half of the free money.", both(one("balances", 0, **{"from": day(-19)}), one("balances", 1, **{"from": day(-19)})), state="MIXED")
    case("idle-for-one-second-less", [5, 16, 25], "The same lots begin one second later.", both(one("balances", 0, **{"from": day(-19, 0, 0, 1)}), one("balances", 1, **{"from": day(-19, 0, 0, 1)})), state="IN_BAND")
    case("old-hold-is-not-idle", [16, 25], "60000 of 160000 are free and old. An old hold of 24000 does not count here. With it the limit of one half would be reached.",
         both(one("balances", 0, **{"from": day(-20)}), one("balances", 4, **{"from": day(-20)}), one("balances", 7, **{"from": day(-20)}), lambda x: x["balances"].pop(8) and None), state="IN_BAND")
    case("four-sales-where-five-are-needed", [19, 24], "Enough buyers, providers and venues, and one sale too few for a price.", None, "five-trades", state="UNKNOWN")
    case("five-sales-where-five-are-needed", [19], "One more sale of one unit, and the price exists.", add("sales", sale(5, "b5", "p2", 1)), "five-trades", state="IN_BAND")
    case("shortage-exactly-at-the-limit", [25], "Two of forty units asked for. The limit of 5 percent is reached.", both(one("sales", 3, units="8", paid="9600"), ch(unserved=[want(1, "b4", "funds", 2, 24000)])), state="DISTRIBUTION_REVIEW")
    case("need-exactly-at-the-low-end", [22, 25], "Work of 38 units. The ratio is exactly 950000, and the band includes its ends.", one("sales", 3, units="8", paid="9600"), state="IN_BAND")
    case("reference-periods-that-differ", [21, 22, 23], "Three different reference entries. Each ratio takes its low end from one and its high end from another.", ch(unserved=[want(1, "b4", "funds", 10, 12000)]), "mixed-reference")
    case("buyer-unknown", [17, 24], "One of five purchases has no known buyer. That is above the limit of 1 percent.", add("sales", sale(5, None, "p2")), state="UNKNOWN")
    case("three-cuts", [15, 22], "Work of 120 units over three cuts against an average stock of 200000, 180000 and 220000.",
         ch(history=[past(8, 180000, 38000000, delivered=(("p1", "check", 24),) + DELIVERED[1:]), past(9, 220000, delivered=(("p1", "check", 16),) + DELIVERED[1:])]), "three-cuts")
    case("three-cuts-and-one-without-a-sale", [15, 22], "Nothing was sold on the first of three days. The work of 80 units has the stock of 120 behind it.", ch(history=[past(8, buyers=(), delivered=()), past(9)]), "three-cuts", state="MIXED")
    case("history-with-a-gap", [15, 24], "One earlier cut is missing.", ch(history=[past(8)]), "three-cuts", state="UNKNOWN")
    case("history-of-the-last-cut-only", [15, 24], "The window needs two earlier cuts, and one is there.", ch(history=[past(9)]), "three-cuts", state="UNKNOWN")
    case("history-with-a-longer-cut", [22, 24], "Two earlier cuts without a gap, and one of them lasted two days.", ch(history=[dict(past(7), end=day(9)), past(9)]), "three-cuts", state="UNKNOWN")
    case("history-of-another-time", [22, 24], "Two earlier cuts, and a day between them is missing.", ch(history=[past(7), past(9)]), "three-cuts", state="UNKNOWN")
    gone = both(ch(capacity=[room("p1", 20, 20)], unserved=[want(1, "b1", "capacity", 12, 14400)]))
    case("third-day-in-a-row", [26], "The two cuts before had the same review.", both(gone, rep("CAPACITY_REVIEW", 2)), state="CAPACITY_REVIEW")
    case("streak-ends-with-another-review", [26], "The last cut had a different review.", both(gone, rep("TIMING_REVIEW", 2)), state="CAPACITY_REVIEW")
    case("streak-ends-with-a-gap", [26], "The last observation ended a day earlier.", both(gone, rep("CAPACITY_REVIEW", 2, day(9))), state="CAPACITY_REVIEW")
    case("no-streak-without-a-review", [26], "A calm day after a calm day has no streak.", rep("IN_BAND", 0), state="IN_BAND")
    case("reference-inside-the-window", [22, 24], "With three cuts the window begins on 8 March, and the last reference entry covers that day.", ch(history=[past(8), past(9)]), "overlap", state="UNKNOWN")
    case("policy-after-the-start", [7, 24], "The policy was issued one second after the cut began.", None, "late", state="UNKNOWN")
    case("late-reversal", [28], "A new revision of the calm day. Sale 2 was reversed later. Work falls in this cut and never becomes negative elsewhere.", one("sales", 1, returned="12000"))
    # Refusals, one fault each
    bad = lambda cid, rules, note, change=None, **k: case(cid, rules, note, change, state="refused", **k)
    bad("refuse-other-policy", [10], "The digest names another policy.", ch(policy_digest=digest(POLICIES["cold"])))
    bad("refuse-evidence-with-an-issuer", [9], "The evidence is not a statement of anybody.", ch(issuer=name("observer")))
    bad("refuse-wrong-length", [10], "The cut is one hour short.", lambda x: x.update(end=day(10, 23)) or [r.update(complete_to=day(10, 23)) for r in x["sources"]] and None)
    bad("refuse-unsorted-rows", [10], "Two rows of sales are out of order.", after=lambda x: x["sales"].reverse())
    bad("refuse-repeated-row", [10], "One lot appears twice with the same bytes.", lambda x: x["balances"].append(copy.deepcopy(x["balances"][0])))
    bad("refuse-repeated-link", [10], "One link appears twice.", ch(links=[["b7", "p2"], ["b7", "p2"]]))
    bad("refuse-group-linked-to-itself", [13], "A link names two different groups.", ch(links=[["b7", "b7"]]))
    bad("refuse-two-lots-that-are-one", [12], "Two lots of 20000 with the same owner, class and period belong into one row of 40000.", both(one("balances", 0, amount="20000"), add("balances", lot("b1", "free", 20000)), lambda x: x["balances"][-1].update(amount="19999"), shave(1)))
    bad("refuse-lot-that-outlasts-the-cut", [12], "A lot that lasts to the end of the cut or longer has null in to.", one("balances", 0, to=E))
    bad("refuse-label-of-another-form", [10], "A label is made from the digest of an identity.", after=lambda x: x["unserved"].append(want(1, "b1", "other")))
    bad("refuse-link-in-the-wrong-order", [13], "The first label of a pair is the lower one.", ch(links=[["b7", "p2"]]), after=lambda x: x["links"][0].reverse())
    bad("refuse-source-named-twice", [11], "One source has two rows for the same part.", lambda x: x["sources"].append(dict(x["sources"][0], after="99")))
    bad("refuse-source-that-counts-back", [11], "The last number is below the first.", src("sales", to="90"))
    bad("refuse-more-records-than-numbers", [11], "The numbers 101 to 140 are 40 records, and the row says 41.", src("sales", records="41"))
    bad("refuse-history-that-names-a-provider-twice", [15], "One provider has two rows for one class.", ch(history=[past(8, delivered=DELIVERED + (("p1", "check", 5),)), past(9)]), p="three-cuts")
    bad("refuse-history-with-deliveries-out-of-order", [10, 15], "The deliveries of an earlier cut are not sorted.", ch(history=[past(8), past(9)]), after=lambda x: x["history"][0]["delivered"].reverse(), p="three-cuts")
    bad("refuse-supply-without-balances", [12], "A supply without the balances that make it up.", ch(balances=None))
    bad("refuse-supply-that-begins-late", [12], "Nobody says what existed in the first hour.", lambda x: x["supply"][0].update(at=day(10, 1)))
    bad("refuse-balances-without-supply", [12], "Nobody says how much exists.", ch(supply=[]))
    bad("refuse-supply-out-of-order", [12], "Two changes of the supply are out of order.", lambda x: x["supply"].extend([{"at": day(10, 12), "amount": "1000000"}, {"at": day(10, 11), "amount": "1000000"}]))
    bad("refuse-second-supply-at-the-start", [12], "Later changes of the supply lie after the start.", lambda x: x["supply"].append({"at": S, "amount": "1000000"}))
    bad("refuse-supply-at-the-end", [12], "A change of the supply belongs to the next cut.", lambda x: x["supply"].append({"at": E, "amount": "1000000"}))
    bad("refuse-payees-out-of-order", [13], "The payees of a sale are not sorted.", one("sales", 0, payees=["r1", "s1"]), after=lambda x: [r["payees"].reverse() for r in x["sales"] if r["payees"]])
    case("history-one-second-short", [15, 22, 24], "Two earlier cuts leave a gap of one second before this cut.",
         ch(history=[past(8), dict(past(9), end=day(9, 23, 59, 59))]), "three-cuts", state="UNKNOWN")
    bad("refuse-history-one-second-late", [15], "The second cut includes the first second of this cut.",
        ch(history=[past(8), dict(past(9), end=day(10, 0, 0, 1))]), p="three-cuts")
    bad("refuse-future-buyer", [15, 21], "Tomorrow's purchase cannot make b5 a known buyer today.",
        ch(unserved=[want(1, "b5", "funds", 10, 12000)], history=[past(9), past(11, buyers=["b1", "b5"])]), p="three-cuts")
    bad("refuse-last-one-second-late", [15, 26], "The observation in last extends into this cut.",
        rep("CAPACITY_REVIEW", 2, day(10, 0, 0, 1)))
    bad("refuse-history-without-length", [15], "An earlier cut ends when it starts.", ch(history=[past(8), dict(past(9), end=day(9))]), p="three-cuts")
    bad("refuse-funds-without-price", [14], "A request refused for lack of money must say what it would have cost.", ch(unserved=[want(1, "b4", "funds", 10, None)]))
    bad("refuse-need-named-twice", [14], "One need appears with two causes.", ch(unserved=[want(1, "b4", "other"), want(1, "b4", "price")]))
    bad("refuse-need-after-the-cut", [14], "The need began when the cut had ended.", ch(unserved=[want(1, "b4", "other", since=E)]))
    bad("refuse-negative-amount", [4], "Amounts have no sign.", one("sales", 0, credited="-5"))
    bad("refuse-number-as-amount", [4], "An amount is a string.", one("sales", 0, paid=12000))
    bad("refuse-lot-outside-the-cut", [12], "The lot ended when the cut began.", add("balances", lot("b1", "outside", 5, day(9), day(10))))
    bad("refuse-lot-after-the-cut", [12], "The lot began when the cut had ended.", add("balances", lot("b1", "outside", 5, E)))
    bad("refuse-owner-missing", [12], "A free lot needs an owner. Without one its class is unknown.", add("balances", lot(None, "free", 5)))
    bad("refuse-payee-of-free-money", [12], "Only a held lot has a payee.", one("balances", 0, payee="p1"))
    bad("refuse-final-without-instant", [13], "A final sale says when it became final.", one("sales", 0, final_at=None))
    bad("refuse-open-with-instant", [13], "An open sale is not final yet.", one("sales", 0, state="open"))
    bad("refuse-used-above-offered", [14], "A provider cannot use more than it offered.", ch(capacity=[room("p1", 10, 11)]))
    bad("refuse-capacity-named-twice", [14], "One provider states two amounts for one class.", ch(capacity=[room("p1", 30, 20), room("p1", 40, 20)]))
    bad("refuse-history-out-of-order", [10, 15], "The later cut stands first.", ch(history=[past(9), past(8)]), p="three-cuts")
    bad("refuse-one-cut-twice-in-the-history", [10, 15], "Two earlier cuts begin at the same instant.", ch(history=[past(8), dict(past(8), input_digest=name("another input"))]), p="three-cuts")
    bad("refuse-history-with-buyers-out-of-order", [15], "The buyers of an earlier cut are not sorted.", ch(history=[past(8), past(9)]), after=lambda x: x["history"][0]["buyers"].reverse(), p="three-cuts")
    bad("refuse-history-that-states-its-work-twice", [15], "A row names its work beside the units from which it follows.", ch(history=[dict(past(8), work_high="40000000"), past(9)]), p="three-cuts")
    bad("refuse-history-with-a-class-outside-the-basket", [15], "Units of a class without a weight.", ch(history=[past(8, low=0), past(9)]), after=lambda x: x["history"][0]["delivered"][0].update({"class": "aside"}), p="three-cuts")
    bad("refuse-history-with-deliveries-to-nobody", [15], "Units were sold, and the row has no buyer.", ch(history=[past(8, buyers=()), past(9)]), p="three-cuts")
    bad("refuse-history-with-buyers-of-nothing", [15], "The row has buyers, and nothing was sold.", ch(history=[past(8, delivered=()), past(9)]), p="three-cuts")
    bad("refuse-history-with-reversed-bounds", [15], "The low bound is above the work of the deliveries.", ch(history=[past(8, low=50000000), past(9)]), p="three-cuts")
    base = POLICIES["daily"]
    for cid, note, broken in (
            ("policy-with-an-empty-band", "The low end of a band is not below its high end.", dict(bands=dict(base["bands"], need_low_ppm=1050000))), ("policy-with-an-empty-price-band", "The same for the price.", dict(bands=dict(base["bands"], price_low_ppm=1100000))),
            ("policy-with-an-unsorted-basket", "The classes are out of order.", dict(basket=base["basket"][::-1])), ("policy-with-one-class-twice", "One class has two weights.", dict(basket=[base["basket"][0], dict(base["basket"][0], weight_ppm=5)])),
            ("policy-with-a-reference-that-ends-when-it-starts", "A reference entry covers no time.", dict(reference=[dict(base["reference"][0], end=base["reference"][0]["start"])])),
            ("policy-without-a-source-for-one-part", "Nobody has to answer for the capacity.", dict(required_sources=sorted([r for r in base["required_sources"] if r["part"] != "capacity"] + [{"issuer": name("second keeper"), "part": "balances"}], key=lambda r: (r["part"], r["issuer"])))),
            ("policy-with-unsorted-sources", "The parts are out of order.", dict(required_sources=base["required_sources"][::-1])), ("policy-with-overlapping-references", "Two reference entries share a day.", dict(reference=[base["reference"][0], dict(base["reference"][1], start=day(1, 12))])),
            ("policy-with-reversed-work", "The low bound of a reference entry is above its high bound.", dict(reference=[dict(base["reference"][0], work_low="40000001")])),
            ("policy-with-a-price-not-in-lowest-terms", "2400 for 2 is written as 1200 for 1.", dict(reference=[dict(base["reference"][0], price={"numerator": "2400", "denominator": "2"})]))):
        POLICIES[cid] = policy(policy_id="vector-" + cid, **broken)
        bad("refuse-" + cid, [7], note, p=cid)


def expected(cid):
    given = next(c for c in CASES if c["id"] == cid)
    try:
        return {"input_digest": digest(given["input"]), "result": liquidity.observe(POLICIES[given["policy"]], given["input"])}
    except Refused as error:
        return {"error": error.code}


def seen_day(cid="calm-day", **changes):
    given = next(c for c in CASES if c["id"] == cid)
    return {"type": "wwap.liquidity-observation", "version": 1, "observation_id": "vector-observation-1", "issuer": name("observer"), "mode": "observe", "revision": "1", "previous": None,
            **{k: given["input"][k] for k in ("policy_digest", "start", "end")}, **expected(cid), "issued_at": day(12), "signatures": SIGNED, **changes}


def write(group, about, cases, records=None):
    assert len({c["id"] for c in cases}) == len(cases)
    head = json.dumps({"document": "WWAP-LIQUIDITY", "document_version": 1, "group": group, "about": about}, indent=1)[:-2]
    if records:
        head += ',\n "records": {\n' + ",\n".join("  " + json.dumps(k) + ": " + json.dumps(v) for k, v in records.items()) + "\n }"
    os.makedirs(os.path.join(HERE, "vectors", "liquidity"), exist_ok=True)
    with open(os.path.join(HERE, "vectors", "liquidity", group + ".json"), "w", encoding="utf-8") as file:
        file.write(head + ',\n "cases": [\n' + ",\n".join("  " + json.dumps(c) for c in cases) + "\n ]\n}\n")
    print(f"{group}: {len(cases)} cases")


# A book of WWAP Ledger as the source of the balances. The expected rows are written by hand from LQO-011 and LQO-012.
BOOK, OTHER, THIRD = name("book"), name("other book"), name("third book")
who = lambda g: name("group " + g)


def pages(*rows, book=BOOK):
    """Entries from rows (when, kind, postings as "account part amount" and perhaps "euro", further members)."""
    out = []
    for n, (when, kind, moves, *more) in enumerate(rows):
        moves = [m.split() for m in moves.split(", ") if m]
        named = {"own": "own", "reversible": "reversible", "missing": "missing", "other": "book:" + OTHER, "third": "book:" + THIRD}
        e = {"type": "wwap.entry", "version": 1, "book": book, "position": str(n), "kind": kind, "records": [], "names": [], "spent": [], "by": None, "from": None, "to": None, "limits": [],
             "postings": [{"account": named.get(a) or (a if a.startswith("old:") else who(a)), "part": part, "asset_id": "test:euro" if euro else "test:credit", "exponent": 2, "delta": amount} for a, part, amount, *euro in moves], "results": [], "since": None, "nonce": "n%d" % n, "recorded_at": when}
        for m in more:
            e.update(copy.deepcopy(m))
        for x in e["names"]:            # LDG-041: the last entry before this one with the same name
            x["last"] = next((b["position"] for b in reversed(out) if x["name"] in [y["name"] for y in b["names"]]), None)
        assert sum(int(p["delta"]) for p in e["postings"]) == 0
        e["postings"].sort(key=lambda p: (p["account"], p["part"], p["asset_id"]))
        out.append(e)
    return out


def tile(entries):
    """LDG-006 for at most 16 entries: one tile."""
    assert len(entries) <= 16
    return raw_digest(b"".join(bytes.fromhex(digest(e).split(":")[1]) for e in entries))


def make_books():
    outside = lambda n: {"names": [{"name": "outside:test-bank/" + n, "last": None, "until": None}], "records": [name("paid in " + n)]}
    back = lambda n: {"names": [{"name": "outside:test-bank/" + n, "last": None, "until": None}, {"name": "outside:test-bank/return of " + n, "last": None, "until": None}], "records": sorted([name("paid in " + n), name("paid out " + n)])}
    order = lambda n, by=None: {"names": [{"name": name("order " + n), "last": None, "until": None}], "records": [name("order " + n)], "by": by and who(by)}
    sent = lambda n, by: {"names": [{"name": name("transfer %d" % n), "last": None, "until": day(1, 12)}], "records": [name("transfer %d" % n)], "by": who(by), "to": {"book": OTHER, "sequence": str(n), "account": who(by), "entry": None, "open": None}}
    got = lambda n, still, refused=0: {"records": [name("transfer %d" % n)], "from": {"book": BOOK, "sequence": str(n), "entry": name("sent %d" % n), "open": [str(still)], "refused": str(refused)}}
    closed = lambda n, account=None, still=None: {"to": {"book": OTHER, "sequence": str(n), "account": account and who(account), "entry": name("answer %d" % n), "open": still and [str(still)]}}
    outer, inner = (sorted(name("order %s, name %d" % (x, i)) for i in (1, 2)) for x in "ab")          # two orders with an acceptance and a quote each
    def deal(acceptance, quote=None, rest=False):
        """The entry that sets money aside names both, and a later one only the acceptance. rest is true when money stays on hold."""
        return {"names": [{"name": n, "last": None, "until": None if n == acceptance and (quote or rest) else day(1, 13)} for n in sorted(x for x in (acceptance, quote) if x)], "records": [acceptance], "by": quote and who("b1")}
    def paused(matter, since):
        return {**matter, "names": [{"name": "pause", "last": None, "until": None}] + matter["names"], "since": since}
    limit = {"limits": [{"book": OTHER, "asset_id": "test:credit", "exponent": 2, "amount": "1000"}]}
    t = lambda h, m=0, s=0: day(1, h, m, s)
    first = pages((t(8), "post", "own free -5000, b1 free 5000", outside("opening")), (t(8), "limit", "", limit), (t(10), "out", "b1 free -700, other held 700", sent(0, "b1")), (t(10, 1), "out", "b1 free -400, other held 400", sent(1, "b1")),
                  (t(10, 2), "out", "b1 free -300, other held 300", sent(2, "b1")), (t(10, 10), "back", "other held -400, b1 free 400", closed(1, "b1")), (t(10, 11), "taken", "other held -1000, other free 1000", closed(2, still=3)))
    last = pages((t(8), "post", "own free -100, p2 free 100", outside("opening")), (t(8), "limit", "", limit), (t(10, 5), "in", "other free -700, p1 free 700", got(0, 1)), (t(10, 6), "refused", "", got(1, 2, 1)), (t(10, 7), "in", "other free -300, p1 free 300", got(2, 3, 1)), book=OTHER)
    # In a clearing book, other pays third
    through = lambda n: {**got(n, n + 1), "to": {"book": THIRD, "sequence": str(n), "account": who("b1"), "entry": None, "open": None}}
    begin = (t(8), "post", "own free -1500, other free 1500", outside("from the first book")), (t(8), "limit", "", limit)
    clearing = pages(*begin, (t(10, 2), "pass", "other free -700, third held 700", through(0)), (t(10, 9), "taken", "third held -700, third free 700", closed(0, still=1)))
    returned = pages(*begin, (t(10, 2), "pass", "other free -700, third held 700", through(0)), (t(10, 3), "pass", "other free -600, third held 600", through(1)), (t(10, 10), "back", "third held -600, b1 free 600", closed(1, "b1")), (t(10, 11), "out", "b1 free -250, other held 250", sent(2, "b1")))
    labels = {**{g: LABELS[g] for g in ("b1", "p1", "p2")}, "b1 and p1 together": group_label([who("b1"), who("p1")])}
    lots = lambda *rows: sorted(({"group": g and labels[g], "payee": None, "class": kind, "amount": str(n), "from": a, "to": z} for g, kind, n, a, z in rows), key=canonical)
    cases = []

    def book(i, note, entries, balances, supply, after=0, start=day(1), end=day(2), size=None, covered_at=None, complete_to=None, rules=(11, 12), **more):
        """size is the number of entries before the end of the cut. Without it that is all of them."""
        size = len(entries) if size is None else size
        source = {"issuer": entries[0]["book"], "after": str(after), "to": str(size), "records": str(size - after), "complete_to": complete_to or end, "digest": tile(entries[:size])}
        cases.append({"id": i, "requirements": ["LQO-%03d" % r for r in rules], "note": note, "book": entries[0]["book"], "asset": ["test:credit", 2], "entries": entries, "covered_at": covered_at or day(3), "after": str(after), "start": start, "end": end, **more,
                      "expect": {"supply": [{"at": a, "amount": str(n)} for a, n in supply], "balances": balances if balances is None else lots(*balances), "source": source}})

    gone = [("b1", "free", 700, t(8), t(10)), ("b1", "free", 400, t(8), t(10, 1)), ("b1", "free", 300, t(8), t(10, 2))]
    left, went = ("b1", "free", 3600, t(8), None), [(t(10), 4300), (t(10, 1), 3900), (t(10, 2), 3600)]
    here, both_parts = ("p2", "free", 100, t(8), None), [("p1", "free", 700, t(10, 5), None), ("p1", "free", 300, t(10, 7), None)]
    book("payments-leave-the-first-book", "b1 sends 700, 400 and 300 to another book. The 400 come back as a new lot.", first, [left, *gone, ("b1", "free", 400, t(10, 10), None)], [(day(1), 0), (t(8), 5000), *went, (t(10, 10), 4000)])
    book("payments-reach-the-last-book", "The other book enters 700 and 300 and refuses 400.", last, [here, *both_parts], [(day(1), 0), (t(8), 100), (t(10, 5), 800), (t(10, 7), 1100)])
    on_its_way = dict(after=2, start=t(9, 5), end=t(10, 5), size=5)
    book("cut-ends-while-payments-are-on-their-way", "The cut ends at 10:05. The first book no longer counts 1400.", first, [left, *gone], [(t(8), 5000), *went], rules=(2, 11, 12), **on_its_way)
    book("the-same-cut-in-the-last-book", "The other book does not count the 1400 yet. What it enters at 10:05 belongs to the next cut.", last, [here], [(t(8), 100)], after=2, start=t(9, 5), end=t(10, 5), size=2, rules=(2, 11, 12))
    book("the-same-cut-with-an-earlier-checkpoint", "An observer that asked at 10:05 has fewer entries and gets the same rows.", first[:5], [left, *gone], [(t(8), 5000), *went], covered_at=t(10, 5), **on_its_way)
    book("checkpoint-one-second-before-the-end", "Another entry can still come before the end, so the part is not available.", first[:5], [left, *gone], [(t(8), 5000), *went], covered_at=t(10, 4, 59), complete_to=t(10, 4, 59), **on_its_way)
    late = dict(after=2, start=t(9, 11), end=t(10, 11))
    book("cut-ends-before-taken-in-the-first-book", "The other book has the 1000. The entry `taken` comes at the end of the cut and would change nothing.", first, [left, *gone, ("b1", "free", 400, t(10, 10), None)], [(t(8), 5000), *went, (t(10, 10), 4000)], size=6, **late)
    book("cut-ends-before-taken-in-the-last-book", "The 1000 are counted here only.", last, [here, *both_parts], [(t(8), 100), (t(10, 5), 800), (t(10, 7), 1100)], size=5, **late)
    book("lots-that-ended-before-the-cut", "The cut begins at 10:01. The lot of 700 ended before and the lot of 400 in that instant, so neither has a row.", first,
         [left, gone[2], ("b1", "free", 400, t(10, 10), None)], [(t(10, 1), 3900), (t(10, 2), 3600), (t(10, 10), 4000)], after=3, start=t(10, 1), end=t(10, 11), size=6)
    book("clearing-book-has-no-money-of-its-own", "A payment passes through. Nobody has an account here.", clearing, [], [(day(1), 0)])
    book("payment-returned-to-the-clearing-book", "600 come back and belong to b1 here. b1 sends 250 of them on.", returned, [("b1", "free", 350, t(10, 10), None), ("b1", "free", 250, t(10, 10), t(10, 11))], [(day(1), 0), (t(10, 10), 600), (t(10, 11), 350)])

    book("money-that-can-still-be-taken-back", "b1 can use 100 from 9:00 on. They are final at 12:00, and nothing changes then.",
         pages((t(9), "post", "reversible free -100, b1 free 100", outside("a")), (t(12), "post", "own free -100, reversible free 100", outside("a"))), [("b1", "free", 100, t(9), None)], [(day(1), 0), (t(9), 100)])
    book("two-payments-that-wait", "60 wait from 9:00 and are final at 11:00. 40 wait from 9:30 and can be used from 12:00. A held lot ends with its own payment, here the older one first.",
         pages((t(9), "post", "reversible held -60, b1 held 60", outside("a")), (t(9, 30), "post", "reversible held -40, b1 held 40", outside("b")),
               (t(11), "post", "b1 held -60, own free -60, b1 free 60, reversible held 60", outside("a")), (t(12), "post", "b1 held -40, reversible free -40, b1 free 40, reversible held 40", outside("b"))),
         [("b1", "held", 60, t(9), t(11)), ("b1", "held", 40, t(9, 30), t(12)), ("b1", "free", 60, t(11), None), ("b1", "free", 40, t(12), None)], [(day(1), 0), (t(9), 60), (t(9, 30), 100)])
    book("taken-back-after-most-of-it-was-spent", "b1 uses 100 and pays 70 to p1. Then the 100 are taken back. b1 loses the 30 that it still has, and 70 are missing. At 12:00 the record keeper replaces them. p1 keeps its money.",
         pages((t(9), "post", "reversible free -100, b1 free 100", outside("a")), (t(10), "post", "b1 free -70, p1 free 70", order("1", "b1")), (t(11), "post", "reversible free 100, b1 free -30, missing free -70", back("a")), (t(12), "post", "own free -70, missing free 70", outside("b"))),
         [("b1", "free", 70, t(9), t(10)), ("b1", "free", 30, t(9), t(11)), ("p1", "free", 70, t(10), None)], [(day(1), 0), (t(9), 100), (t(11), 70)])
    book("money-ordered-out", "b1 orders 40 out, and they leave. It orders 25 out, and they are not sent. The 25 are a new lot then.",
         pages((t(8), "post", "own free -100, b1 free 100", outside("a")), (t(9), "post", "b1 free -40, b1 held 40", order("1", "b1")), (t(10), "post", "b1 held -40, own free 40", order("1")),
               (t(11), "post", "b1 free -25, b1 held 25", order("2", "b1")), (t(12), "post", "b1 held -25, b1 free 25", order("2"))),
         [("b1", "free", 40, t(8), t(9)), ("b1", "held", 40, t(9), t(10)), ("b1", "free", 25, t(8), t(11)), ("b1", "held", 25, t(11), t(12)), ("b1", "free", 35, t(8), None), ("b1", "free", 25, t(12), None)], [(day(1), 0), (t(8), 100), (t(10), 60)])
    old = day(-20)
    book("the-newest-units-leave-first", "b1 has 100 since February and 50 since yesterday. It pays 50 to p1 today, and the 100 go on resting.",
         pages((old, "post", "own free -100, b1 free 100", outside("a")), (day(9), "post", "own free -50, b1 free 50", outside("b")), (day(10, 12), "post", "b1 free -50, p1 free 50", order("1", "b1"))),
         [("b1", "free", 100, old, None), ("b1", "free", 50, day(9), day(10, 12)), ("p1", "free", 50, day(10, 12), None)], [(day(9), 150)], after=2, start=S, end=E, covered_at=E)
    book("in-and-out-in-one-second", "At 10:00 b1 gets 50 from p1 and pays 50 to p2. Its total is the same after this second, so its lot goes on.",
         pages((t(8), "post", "own free -150, b1 free 100, p1 free 50", outside("a")), (t(10), "post", "p1 free -50, b1 free 50", order("1", "p1")), (t(10), "post", "b1 free -50, p2 free 50", order("2", "b1"))),
         [("b1", "free", 100, t(8), None), ("p1", "free", 50, t(8), t(10)), ("p2", "free", 50, t(10), None)], [(day(1), 0), (t(8), 150)])
    book("another-asset-in-the-same-book", "b1 changes 40 for 30 of another asset with p1. The cut covers the first asset only.",
         pages((t(8), "post", "own free -100, b1 free 100, own free -30 euro, p1 free 30 euro", outside("a")), (t(10), "post", "b1 free -40, p1 free 40, b1 free 30 euro, p1 free -30 euro", order("1", "b1"))),
         [("b1", "free", 60, t(8), None), ("b1", "free", 40, t(8), t(10)), ("p1", "free", 40, t(10), None)], [(day(1), 0), (t(8), 100)], rules=(2, 12))
    whole = [(day(1), 0), (t(8), 100)]
    bought = [("b1", "free", 60, t(8), t(9)), ("b1", "free", 40, t(8), t(9, 30)), ("b1", "held", 60, t(9), t(11)), ("b1", "held", 40, t(9, 30), t(12)), ("p1", "free", 60, t(11), None), ("b1", "free", 40, t(12), None)]
    for i, note, a, b in (("purchases-whose-acceptance-sorts-first", "The name of the acceptance comes before the digest of the quote", outer, inner), ("purchases-whose-quote-sorts-first", "The digest of the quote comes before the name of the acceptance", outer[::-1], inner[::-1])):
        book(i, "b1 sets 60 aside for one purchase and 40 for another. The first is paid at 11:00 and the second returns at 12:00. " + note + ", and the entry that ends a purchase names the acceptance alone.",
             pages((t(8), "post", "own free -100, b1 free 100", outside("a")), (t(9), "post", "b1 free -60, b1 held 60", deal(*a)), (t(9, 30), "post", "b1 free -40, b1 held 40", deal(*b)),
                   (t(11), "post", "b1 held -60, p1 free 60", deal(a[0])), (t(12), "post", "b1 held -40, b1 free 40", deal(b[0]))), bought, whole, rules=(12,))
    book("entries-that-also-state-a-pause", "The entry that sets 60 aside and the one that returns 40 both have the name `pause`. That does not make them one purchase.",
         pages((t(8), "post", "own free -100, b1 free 100", outside("a")), (t(9), "post", "b1 free -60, b1 held 60", paused(deal(*outer), t(8, 50))), (t(9, 30), "post", "b1 free -40, b1 held 40", deal(*inner)),
               (t(11), "post", "b1 held -40, b1 free 40", paused(deal(inner[0]), t(10, 50))), (t(12), "post", "b1 held -60, p1 free 60", deal(outer[0]))),
         [("b1", "free", 60, t(8), t(9)), ("b1", "free", 40, t(8), t(9, 30)), ("b1", "held", 60, t(9), t(12)), ("b1", "held", 40, t(9, 30), t(11)), ("b1", "free", 40, t(11), None), ("p1", "free", 60, t(12), None)], whole, rules=(12,))
    book("order-that-is-paid-in-two-parts", "An order over 60 pays 20 and later 40. The 10 of a later order stay on hold.",
         pages((t(8), "post", "own free -100, b1 free 100", outside("a")), (t(9), "post", "b1 free -60, b1 held 60", deal(*outer)), (t(9, 30), "post", "b1 free -10, b1 held 10", deal(*inner)),
               (t(10), "post", "b1 held -20, p1 free 20", deal(outer[0], rest=True)), (t(11), "post", "b1 held -40, p1 free 40", deal(outer[0]))),
         [("b1", "free", 30, t(8), None), ("b1", "free", 60, t(8), t(9)), ("b1", "free", 10, t(8), t(9, 30)), ("b1", "held", 20, t(9), t(10)), ("b1", "held", 40, t(9), t(11)), ("b1", "held", 10, t(9, 30), None), ("p1", "free", 20, t(10), None), ("p1", "free", 40, t(11), None)], whole, rules=(12,))
    book("two-accounts-of-one-group", "b1 and p1 belong together. b1 pays 30 to p1, and the group has as much as before. Then b1 pays 50 to p2. The newest units of the group leave, which p1 got at 9:00.",
         pages((t(8), "post", "own free -100, b1 free 100", outside("a")), (t(9), "post", "own free -50, p1 free 50", outside("b")), (t(10), "post", "b1 free -30, p1 free 30", order("1", "b1")), (t(11), "post", "b1 free -50, p2 free 50", order("2", "b1"))),
         [("b1 and p1 together", "free", 100, t(8), None), ("b1 and p1 together", "free", 50, t(9), t(11)), ("p2", "free", 50, t(11), None)], [*whole, (t(9), 150)], rules=(10, 12), together=[sorted([who("b1"), who("p1")])])
    shown = lambda n, by: {"names": [{"name": name("older account " + n), "last": None, "until": None}], "records": [name("older account " + n)], "by": who(by)}
    book("accounts-of-an-older-ledger", "The book took over 100 of Anna, 20 of b1 and later 50 of Bert. Anna and Bert had not shown an identity. At 10:00 b1 proves that the account of Anna is its own.",
         pages((t(8), "carry", "own free -120, old:anna free 100, b1 free 20"), (t(8, 1), "carry", "own free -50, old:bert free 50"), (t(10), "post", "old:anna free -100, b1 free 100", shown("anna", "b1"))),
         [(None, "unknown", 100, t(8), t(10)), (None, "unknown", 50, t(8, 1), None), ("b1", "free", 20, t(8), None), ("b1", "free", 100, t(10), None)], [(day(1), 0), (t(8), 120), (t(8, 1), 170)], rules=(12,))
    most = 10 ** 24 - 1
    book("supply-with-24-digits", "The largest amount that fits.", pages((t(8), "post", "own free -%d, b1 free %d" % (most, most), outside("a"))), [("b1", "free", most, t(8), None)], [(day(1), 0), (t(8), most)], rules=(4, 12))
    book("supply-with-25-digits", "One unit more does not fit. The balances are not available, and the row of sources stays.", pages((t(8), "post", "own free -%d, b1 free %d" % (most, most), outside("a")), (t(9), "post", "own free -1, b1 free 1", outside("b"))), None, [], rules=(4, 12))
    for c in cases:
        for e in c["entries"]:
            check_form(e, "wwap.entry")
    write("books", "For one asset and cut, return {supply, balances, source}. The entries form a covered history. "
          "source is the LQO-011 row without part. covered_at is the time of the latest covering checkpoint. "
          "after is the previous to. Keep the lots even if complete_to falls short of end. If the supply cannot fit, "
          "return empty supply and null balances. payee is null because the entries alone do not identify it. "
          "together lists groups of more than one identity. The notes use the short names in groups.", cases, {"groups": labels})


def main():
    make_cases()
    make_books()
    for c in CASES:                # the state that a person expects, beside the numbers of the reference
        got, wanted = expected(c["id"]), WANTED[c["id"]]
        assert wanted is None or ("error" in got if wanted == "refused" else got.get("result", {}).get("state") == wanted), (c["id"], wanted, got)
    for cid, need in NEED.items():
        assert expected(cid)["result"]["ratios"]["need"] == dict(zip(("low_ppm", "high_ppm"), need)), (cid, expected(cid)["result"]["ratios"])
    label = lambda i, *names: {"id": i, "requirements": ["LQO-010"], "identities": [name(n) for n in names], "expect": {"label": group_label([name(n) for n in names])}}
    write("labels", "For the identities of one group return {label} (LQO-010).", [label("one-identity", "group b1"), label("two-identities", "group b1", "group b2"), label("the-same-two-in-another-order", "group b2", "group b1")])
    write("results", "Given a policy by name and an input, return {input_digest, result} or {error}. The notes use the short names in groups.",
          [dict(c, expect=expected(c["id"])) for c in CASES], {**POLICIES, "groups": LABELS})

    short = lambda cid, **changes: {k: v for k, v in seen_day(cid, **changes).items() if k in ("policy_digest", "input_digest", "start", "end", "result")}
    wrong = copy.deepcopy(expected("calm-day")["result"])
    wrong["work"]["high"] = "40000001"
    pairs = [("agree", "Same policy, input and result.", short("calm-day"), short("calm-day"), "agree"), ("conflict", "Same input, and the results differ by one unit.", short("calm-day"), short("calm-day", result=wrong), "conflict"),
             ("different-evidence", "One observer knew of the reversal.", short("calm-day"), short("late-reversal"), "different-evidence"), ("another-policy", "Two policies.", short("calm-day"), short("policy-after-the-start"), "not-comparable"),
             ("another-day", "Two days.", short("calm-day"), short("calm-day", start=day(11), end=day(12)), "not-comparable")]
    write("comparisons", "Compare the supplied members of two observations (LQO-029). Return {outcome}.",
          [{"id": i, "requirements": ["LQO-029"], "note": n, "observations": [a, b], "expect": {"outcome": e}} for i, n, a, b, e in pairs])

    day_input = lambda cid: next(c for c in CASES if c["id"] == cid)["input"]
    good, fine, form, link = seen_day(), {"accepted": True}, {"error": "MALFORMED"}, {"error": "BINDING_MISMATCH"}
    more = lambda **changes: {**good, **changes}
    other = copy.deepcopy(day_input("calm-day"))
    other["sources"][0]["digest"] = name("another statement")
    row = lambda i, note, record, expect, **extra: {"id": i, "requirements": ["LQO-027"], "note": note, "policy": "daily", "observation": record, **extra, "expect": expect}
    write("observations", "Check an observation after its signatures. Repeat the calculation if input is present. On success return an object with accepted set to true. On refusal return the error code in error.", [
        row("without-the-input", "A reader that may not see the evidence checks the form and the policy.", good, fine), row("with-the-input", "The same result comes out.", good, fine, input=day_input("calm-day")),
        row("second-revision", "It names the one before it.", more(revision="2", previous=digest(good)), fine), row("second-revision-without-the-first", "It names nothing.", more(revision="2"), link),
        row("first-revision-names-another", "Nothing came before the first.", more(previous=digest(good)), link), row("another-mode", "An observation never acts.", more(mode="enforce"), form),
        row("result-with-another-member", "A remedy is not part of a result.", more(result={**good["result"], "remedy": "issue"}), form),
        row("result-without-stops", "A missing member is not an empty one.", more(result={k: v for k, v in good["result"].items() if k != "stops"}), form),
        row("another-policy", "The digest names a policy that the reader does not have.", more(policy_digest=digest(POLICIES["cold"])), link),
        row("wrong-length", "The cut is an hour short.", more(end=day(10, 23)), link), row("one-unit-too-much", "The input gives another result.", more(result=wrong), link, input=day_input("calm-day")),
        row("another-input", "The digest names other evidence.", good, link, input=day_input("late-reversal")),
        row("another-input-with-the-same-result", "One source signed another statement. The result would be the same, and the digest is not.", good, link, input=other),
        row("another-hour-than-the-input", "The cut of the observation begins one hour later than the cut of the input.", more(start=day(10, 1), end=day(11, 1)), link, input=day_input("calm-day")),
    ], {"daily": POLICIES["daily"]})

    case = lambda i, rule, expect, record: {"id": i, "requirements": [rule], "expected_type": record["type"], "record": record, "expect": expect}
    cases = []
    for kind, rule, record in (("policy", "LQO-007", POLICIES["daily"]), ("observation", "LQO-027", good)):
        cases += [case(kind, rule, fine, record), case(kind + "-with-unknown-member", rule, form, {**record, "note": "hello"}), case(kind + "-without-issued-at", rule, form, {k: v for k, v in record.items() if k != "issued_at"})]
    write("forms", "Check record against expected_type. On success return an object with accepted set to true. On refusal return the error code in error.", cases)


if __name__ == "__main__":
    main()
