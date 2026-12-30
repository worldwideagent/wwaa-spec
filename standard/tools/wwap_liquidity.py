"""Readable reference for WWAP Liquidity: evidence in, one result out. It moves nothing. Standard library only. liquidity.md decides."""
from collections import Counter, defaultdict
from math import gcd

import wwap_core as core
from wwap_core import Refused, canonical, digest, raw_digest, seconds
from wwap_ledger import root

MILLION = 1000000
CAP = 10**12
WEEK = 604800
PARTS = ("balances", "sales", "unserved", "capacity")
CLASSES = ("free", "held", "bond", "outside", "collector", "unknown")
CAUSES = ("funds", "capacity", "price", "other")
SIDES = ("buyer", "provider", "venue")
YARDSTICK = {"REFERENCE_SHORT", "REFERENCE_OVERLAP", "POLICY_LATE"}


def need(ok, code, detail):
    if not ok:
        raise Refused(code, detail)


def form(ok, detail):
    need(ok, "MALFORMED", detail)


def ascending(values):
    return all(a < b for a, b in zip(values, values[1:]))


def group_label(identities):
    """LQO-010"""
    return "g" + raw_digest(min(identities).encode("ascii")).split(":")[1][:32]


def check_input(policy, data):
    """LQO-007 and LQO-010 to LQO-015"""
    core.check_record(policy, "wwap.liquidity-policy")
    form(core.fits(data, "wwap.liquidity-input"), "input")
    need(data["policy_digest"] == digest(policy), "BINDING_MISMATCH", "policy_digest")
    b = policy["bands"]
    form(b["need_low_ppm"] < b["need_high_ppm"] and b["price_low_ppm"] < b["price_high_ppm"], "bands")
    form(ascending([r["class"] for r in policy["basket"]]), "basket order")
    form(ascending([(r["part"], r["issuer"]) for r in policy["required_sources"]]), "required_sources order")
    form({r["part"] for r in policy["required_sources"]} == set(PARTS), "required_sources parts")
    spans = [(seconds(r["start"]), seconds(r["end"])) for r in policy["reference"]]
    form(all(s < e for s, e in spans) and all(a[1] <= c[0] for a, c in zip(spans, spans[1:])), "reference order")
    for r in policy["reference"]:
        form(int(r["work_low"]) <= int(r["work_high"]), "reference work")
        form(gcd(int(r["price"]["numerator"]), int(r["price"]["denominator"])) == 1, "reference price terms")
    start, end = seconds(data["start"]), seconds(data["end"])
    form(end - start == policy["cut_seconds"], "cut length")
    for name in ("sources", "links") + PARTS:
        if data[name] is not None:
            form(ascending([canonical(r) for r in data[name]]), name + " order")
    form(all(a < c for a, c in data["links"]), "links pair")
    form(len({(r["part"], r["issuer"]) for r in data["sources"]}) == len(data["sources"]), "sources repeated")
    form(all(int(r["after"]) + int(r["records"]) <= int(r["to"]) for r in data["sources"]), "sources positions")
    at = [seconds(r["at"]) for r in data["supply"]]
    if data["balances"] is None:
        form(not at, "supply without balances")
    else:
        form(at and at[0] <= start and ascending(at) and all(start < t < end for t in at[1:]), "supply")
        form(len({canonical({**r, "amount": "0"}) for r in data["balances"]}) == len(data["balances"]), "lots that belong together")
        for r in data["balances"]:
            a, z = seconds(r["from"]), None if r["to"] is None else seconds(r["to"])
            form(a < end and (z is None or max(a, start) < z < end), "period of a lot")
            form(r["group"] is not None or r["class"] not in ("free", "held", "bond"), "lot group")
            form(r["payee"] is None or r["class"] == "held", "lot payee")
    for r in data["sales"] or ():
        form((r["state"] == "final") == (r["final_at"] is not None), "final_at")
        form(ascending(r["payees"]), "payees order")
    wants = [r["need"] for r in data["unserved"] or ()]
    form(len(set(wants)) == len(wants), "need repeated")
    form(all(seconds(r["since"]) < end and (r["cause"] != "funds" or r["price"] is not None) for r in data["unserved"] or ()), "unserved")
    places = [(r["provider"], r["class"]) for r in data["capacity"] or ()]
    form(len(set(places)) == len(places), "capacity repeated")
    form(all(int(r["used"]) <= int(r["offered"]) for r in data["capacity"] or ()), "capacity used")
    spans = [(seconds(r["start"]), seconds(r["end"])) for r in data["history"]]
    form(all(s < e <= start for s, e in spans) and all(a[0] < c[0] for a, c in zip(spans, spans[1:])), "history order")
    form(data["last"] is None or seconds(data["last"]["end"]) <= start, "last cut")
    weights = {r["class"]: r["weight_ppm"] for r in policy["basket"]}
    form(all(d["class"] in weights for r in data["history"] for d in r["delivered"]), "delivered class")
    form(all(int(r["work_low"]) <= work_of(r["delivered"], weights) and bool(r["buyers"]) == bool(r["delivered"]) and ascending(r["buyers"]) and ascending([canonical(d) for d in r["delivered"]]) for r in data["history"]), "history rows")
    form(all(len({(d["provider"], d["class"]) for d in r["delivered"]}) == len(r["delivered"]) for r in data["history"]), "delivered repeated")


def read_book(book, asset, entries, covered_at, after, start, end, groups=()):
    """LQO-011 and LQO-012 for a book of WWAP Ledger. asset is an asset_id with its exponent, and groups has the groups of more than one identity.
    covered_at is the issued_at of the newest covered checkpoint that extends these entries, and after the `to` of the previous cut.
    The payee of a held lot is null here, because entries alone do not tell it. Nor does a posting show that one matter took over held money of another, such as an order that is paid from the hold of its call."""
    used = [e for e in entries if e["recorded_at"] < end]
    rows, supply, matters = Counter(), [], []
    lots = defaultdict(list)                               # (group, class, matter or old account) -> [from, amount], the oldest first
    labels = {i: group_label(g) for g in groups for i in g}

    def ended(place, a, z, amount):
        if z is None or max(a, start) < z:
            rows[place[0], place[1], a, z] += amount

    def matter(group, entry, delta):
        """The order, pledge, allowance or payment behind a held part. Two entries about one matter have a name in common (LDG-041). The name of a pause says nothing about it."""
        names = {n["name"] for n in entry["names"]} - {"pause"}
        found = [i for i, (g, known) in enumerate(matters) if g == group and known & names]
        need(len(found) == 1 or not found and delta > 0, "EVIDENCE_MISSING", "the entries do not tell which held lot changes")
        if not found:
            matters.append((group, names))
        return found[0] if found else len(matters) - 1

    for t in sorted({e["recorded_at"] for e in used}):     # a second has the state after its last entry
        change, whole = Counter(), 0
        for e in (e for e in used if e["recorded_at"] == t):
            for p in (p for p in e["postings"] if [p["asset_id"], p["exponent"]] == asset):
                account, delta = p["account"], int(p["delta"])
                if account in ("own", "reversible", "missing") or account.startswith("book:"):
                    whole -= delta
                elif account.startswith("old:"):
                    change[None, "unknown", account] += delta
                else:
                    group = labels.get(account) or group_label([account])
                    change[group, p["part"], matter(group, e, delta) if p["part"] == "held" else None] += delta
        if whole:
            supply.append({"at": t, "amount": str(int(supply[-1]["amount"] if supply else "0") + whole)})
        for place, delta in change.items():
            if delta > 0:
                lots[place].append([t, delta])
            while delta < 0:                               # the latest lots end first
                need(lots[place], "EVIDENCE_MISSING", "the entries do not tell which held lot changes")
                a, amount = lots[place].pop()
                part = min(-delta, amount)
                ended(place, a, t, part)
                delta += part
                if amount > part:
                    lots[place].append([a, amount - part])
    for place, rest in lots.items():
        for a, amount in rest:
            ended(place, a, None, amount)
    before = [r for r in supply if r["at"] <= start][-1:] or [{"at": start, "amount": "0"}]
    supply = before + [r for r in supply if r["at"] > start]
    balances = sorted(({"group": g, "payee": None, "class": kind, "amount": str(n), "from": a, "to": z} for (g, kind, a, z), n in rows.items()), key=canonical)
    if any(len(r["amount"]) > 24 for r in supply + balances):       # LQO-004
        supply, balances = [], None
    return {"supply": supply, "balances": balances,
            "source": {"issuer": book, "after": after, "to": str(len(used)), "records": str(len(used) - int(after)), "complete_to": min(covered_at, end), "digest": root([digest(e) for e in used])}}


def work_of(delivered, weights):
    """LQO-015: the work of the units in a row of history."""
    return sum(int(d["units"]) * weights[d["class"]] for d in delivered)


def stocks(policy, data, start, end):
    """LQO-016: one sweep over the instants at which something changes."""
    change = defaultdict(lambda: [0, 0])
    closing, area = dict.fromkeys(CLASSES, 0), dict.fromkeys(("free", "held", "bond"), 0)
    idle, oldest, live = 0, None, []
    for r in data["balances"]:
        amount, a = int(r["amount"]), seconds(r["from"])
        lo, hi = max(a, start), end if r["to"] is None else seconds(r["to"])
        change[lo][0] += amount
        change[lo][1] += 1
        change[hi][0] -= amount
        change[hi][1] -= 1
        if r["class"] in area:
            area[r["class"]] += amount * (hi - lo)
        if hi == end:
            closing[r["class"]] += amount
            live.append((r, amount))
            if r["class"] == "free" and a <= end - policy["limits"]["idle_seconds"]:
                idle += amount
            if r["class"] == "held":
                oldest = max(oldest or 0, end - a)
    supply = {max(seconds(r["at"]), start): int(r["amount"]) for r in data["supply"]}
    total = count = have = 0
    for t in sorted(set(change) | set(supply)):
        if t >= end:
            break
        have = supply.get(t, have)
        total += change[t][0]
        count += change[t][1]
        if not 0 <= have - total <= max(count - 1, 0):
            return None, []
    return {"supply": have, "rounding": have - total, "closing": closing, "area": area, "idle_free": idle, "oldest_hold_seconds": oldest}, live


def fee_too_low(r, size, policy):
    return int(r["fee"]) * MILLION < int(policy["minimum_fee"]) * size


def reason(r, size, twice, weights, policy, links, start, end):
    """LQO-017"""
    if r["operation"] != r["root"]:
        return "nested"
    if twice[r["root"], r["item"]] > 1:
        return "conflict"
    if r["state"] != "final":
        return r["state"]
    ripe = seconds(r["final_at"]) + policy["maturity_seconds"]
    if ripe < start:
        return "earlier"
    if ripe >= end:
        return "later"
    if r["class"] not in weights:
        return "other-class"
    if r["units"] == "0":
        return "no-units"
    if r["returned"] is None:
        return "unattributed"
    if int(r["returned"]) + int(r["credited"]) >= int(r["paid"]):
        return "nothing-kept"
    if r["buyer"] is None or r["provider"] is None or r["funding"] == "unknown":
        return "unknown-party"
    paid = [r["provider"]] + r["payees"]
    if r["buyer"] in paid or any((min(r["buyer"], p), max(r["buyer"], p)) in links for p in paid):
        return "related"
    if r["funding"] == "sponsored":
        return "sponsored"
    return "low-fee" if fee_too_low(r, size, policy) else None


def work(policy, data, weights, start, end):
    """LQO-018. Returns the result, the qualified rows and the contested work with a sufficient fee."""
    twice = Counter((r["root"], r["item"]) for r in data["sales"] if r["operation"] == r["root"])
    links, disputed = {tuple(p) for p in data["links"]}, 0
    good, left = [], defaultdict(lambda: [0, 0])
    for r in data["sales"]:
        size = int(r["units"]) * weights.get(r["class"], 0)
        why = reason(r, size, twice, weights, policy, links, start, end)
        if why:
            left[why][0] += 1
            left[why][1] += size
            disputed += size if why == "contested" and not fee_too_low(r, size, policy) else 0
        else:
            good.append(dict(r, work=size, kept=int(r["paid"]) - int(r["returned"]) - int(r["credited"])))
    pairs = {(r["buyer"], r["provider"]) for r in good}
    high = sum(r["work"] for r in good)
    both = sum(r["work"] for r in good if (r["provider"], r["buyer"]) in pairs)
    return {"high": high, "low": high - both, "rows": len(good), "buyers": len({b for b, _ in pairs}), "providers": len({p for _, p in pairs}),
            "turnover": sum(r["kept"] for r in good), "excluded": [{"reason": k, "rows": left[k][0], "work": left[k][1]} for k in sorted(left)]}, good, disputed


class Ratio:
    """A price as a reduced pair of integers, compared by cross multiplication."""
    __slots__ = ("n", "d")

    def __init__(self, n, d):
        g = gcd(n, d)
        self.n, self.d = n // g, d // g

    def __lt__(self, other):
        return self.n * other.d < other.n * self.d

    def out(self):
        return {"numerator": str(self.n), "denominator": str(self.d)}


def median(entries):
    """LQO-020"""
    entries, so_far = sorted(entries, key=lambda e: e[0]), 0
    whole = sum(w for _, w in entries)
    for value, weight in entries:
        so_far += weight
        if 2 * so_far >= whole:
            return value


def price_of(sales, cap):
    pairs = defaultdict(list)
    for r in sales:
        pairs[r["buyer"], r["provider"]].append((r["price"], r["work"]))
    return median([(median(e), min(sum(w for _, w in e), cap)) for e in pairs.values()])


def price(policy, good):
    """LQO-019 and LQO-020. Returns the price, or None and the stop."""
    rule = policy["price_rule"]
    sales = [dict(r, price=Ratio(r["kept"] * MILLION, r["work"])) for r in good if r["venue"] is not None and int(r["offers"]) >= rule["min_offers"]]
    share = {s: Counter() for s in SIDES}
    for r in sales:
        for s in SIDES:
            share[s][r[s]] += r["work"]
    if len(sales) < rule["min_trades"] or any(len(share[s]) < rule["min_groups"][s] for s in SIDES):
        return None, "PRICE_THIN"
    total = sum(r["work"] for r in sales)
    if any(max(share[s].values()) * MILLION > rule["max_share_ppm"][s] * total for s in SIDES):
        return None, "PRICE_CONCENTRATED"
    cap = int(rule["pair_cap"])
    central = price_of(sales, cap)
    every = [central] + [price_of([r for r in sales if r[s] != g], cap) for s in SIDES if len(share[s]) > 1 for g in share[s]]
    return {"central": central, "low": min(every), "high": max(every), "trades": len(sales),
            "buyers": len(share["buyer"]), "providers": len(share["provider"]), "venues": len(share["venue"])}, None


def demand(data, weights, stock, live, sold, good, end, reuse):
    """LQO-021"""
    known = {r["buyer"] for r in good} | {b for row in data["history"] for b in row["buyers"]}
    units, bill, waiting, newcomers, oldest = {c: Counter() for c in CAUSES}, Counter(), set(), 0, None
    for r in data["unserved"]:
        if r["class"] not in weights:
            continue
        if r["buyer"] not in known:
            newcomers += int(r["units"]) * weights[r["class"]]
            continue
        units[r["cause"]][r["class"]] += int(r["units"])
        oldest = max(oldest or 0, end - seconds(r["since"]))
        if r["cause"] == "funds":
            bill[r["buyer"]] += int(r["price"])
        if r["cause"] == "capacity":
            waiting.add(r["buyer"])
    delivered, idle = Counter(), Counter()          # the most units of one provider and class in one cut
    for r in good:
        delivered[r["provider"], r["class"]] += int(r["units"])
    for r in (d for row in data["history"] for d in row["delivered"]):
        delivered[r["provider"], r["class"]] = max(delivered[r["provider"], r["class"]], int(r["units"]))
    for r in data["capacity"]:
        idle[r["class"]] += min(int(r["offered"]) - int(r["used"]), delivered[r["provider"], r["class"]])
    free, coming = Counter(), Counter()
    for r, amount in live:
        if r["class"] == "free":
            free[r["group"]] += amount
        elif r["payee"] not in (None, r["group"]):
            coming[r["payee"]] += amount
    lack = {b: max(0, bill[b] - free[b]) for b in bill}
    unserved = {c: sum(n * weights[k] for k, n in units[c].items()) for c in CAUSES}
    return {"unserved": unserved, "newcomers": newcomers, "asked": sold["high"] + sum(unserved.values()),
            "fundable": sum(weights[k] * min(n, idle[k]) for k, n in units["funds"].items()),
            "capacity_short": sum(weights[k] * max(0, n - idle[k]) for k, n in units["capacity"].items()),
            "rationed_groups": len(bill), "waiting_groups": len(waiting), "short": sum(lack.values()), "incoming": sum(coming[b] for b in bill), "reuse_ppm": reuse,
            "covered": None if reuse is None else sum(min(lack[b], coming[b] * reuse // MILLION) for b in bill),
            "free_elsewhere": stock["closing"]["free"] - sum(free[b] for b in bill), "oldest_seconds": oldest}


def floor_ppm(n, d):
    return min(CAP, MILLION * n // d)


def ceil_ppm(n, d):
    return min(CAP, -(-MILLION * n // d))


def ready(policy, data, part, end):
    """LQO-011: whether a part is available."""
    if data[part] is None:
        return False
    have = {(r["part"], r["issuer"]): r for r in data["sources"]}
    for want in policy["required_sources"]:
        if want["part"] == part:
            row = have.get((part, want["issuer"]))
            if row is None or seconds(row["complete_to"]) < end or int(row["records"]) != int(row["to"]) - int(row["after"]):
                return False
    return True


def written(value):
    """Counts, amounts, work and areas are strings. Seconds and parts per million stay integers."""
    if isinstance(value, dict):
        return {k: v if k in ("oldest_seconds", "oldest_hold_seconds", "reuse_ppm") else written(v) for k, v in value.items()}
    if isinstance(value, list):
        return [written(v) for v in value]
    if isinstance(value, Ratio):
        return value.out()
    return str(value) if type(value) is int else value


def observe(policy, data):
    """The result of LQO-027, or Refused."""
    check_input(policy, data)
    start, end = seconds(data["start"]), seconds(data["end"])
    weights = {r["class"]: r["weight_ppm"] for r in policy["basket"]}
    limits, bands, stops, found = policy["limits"], policy["bands"], set(), set()
    open_parts = {p: ready(policy, data, p, end) for p in PARTS}
    stops |= {p.upper() + "_MISSING" for p in PARTS if not open_parts[p]}
    stock = sold = cost = wants = None
    live, good = [], []
    if open_parts["balances"]:
        stock, live = stocks(policy, data, start, end)
        if stock is None:
            stops.add("STOCK_NOT_BALANCED")
        else:
            if stock["closing"]["unknown"] * MILLION > limits["unknown_ppm"] * stock["supply"]:
                stops.add("OWNERS_UNKNOWN")
            if stock["closing"]["free"] and stock["idle_free"] * MILLION >= limits["idle_ppm"] * stock["closing"]["free"]:
                found.add("BALANCES_IDLE")
    if open_parts["sales"]:
        sold, good, disputed = work(policy, data, weights, start, end)
        left = {r["reason"]: r["work"] for r in sold["excluded"]}
        if "conflict" in left:
            stops.add("SALE_CONFLICT")
        for bad, limit, stop in ((left.get("unknown-party", 0), "unknown_ppm", "PARTIES_UNKNOWN"), (disputed, "contested_ppm", "SALES_CONTESTED")):
            if bad * MILLION > limits[limit] * (bad + sold["high"]):
                stops.add(stop)
        if sold["low"] < sold["high"]:
            found.add("TRADE_BOTH_WAYS")
        cost, stop = price(policy, good)
        if stop:
            stops.add(stop)
    past = [(seconds(r["start"]), seconds(r["end"])) for r in data["history"]]
    chain = past + [(start, end)]
    whole = len(past) == policy["window_cuts"] - 1 and all(b - a == policy["cut_seconds"] for a, b in past) and all(a[1] == b[0] for a, b in zip(chain, chain[1:]))
    begin, ref = chain[0][0] if whole else start, policy["reference"]
    if not whole:
        stops.add("HISTORY_INCOMPLETE")
    if sum(seconds(r["end"]) - seconds(r["start"]) for r in ref) < WEEK:
        stops.add("REFERENCE_SHORT")
    if any(seconds(r["end"]) > begin for r in ref):
        stops.add("REFERENCE_OVERLAP")
    if seconds(policy["issued_at"]) > begin:
        stops.add("POLICY_LATE")
    fair = not stops & YARDSTICK
    if stock and sold and open_parts["unserved"] and open_parts["capacity"]:
        reuse = None
        if fair:
            reuse = min(CAP, max(MILLION, min(MILLION * int(r["turnover"]) * (end - start) // int(r["stock_area"]) for r in ref)))
        wants = demand(data, weights, stock, live, sold, good, end, reuse)
        for size, groups, finding in (("capacity_short", "waiting_groups", "CAPACITY_SHORT"), ("fundable", "rationed_groups", "PAYERS_SHORT")):
            if wants[size] and wants[size] * MILLION >= limits["unserved_ppm"] * wants["asked"] and wants[groups] >= limits["rationed_groups"]:
                found.add(finding)
        if fair:
            rest = wants["short"] - wants["covered"]
            if wants["short"] and not rest:
                found.add("RECEIPTS_ON_HOLD")
            if rest and wants["free_elsewhere"] * reuse >= rest * MILLION:
                found.add("FREE_ELSEWHERE")
    ratios = {"need": None, "price": None}
    if stock and sold and whole:
        area = sum(stock["area"].values()) + sum(int(r["stock_area"]) for r in data["history"])
        low = sold["low"] + sum(int(r["work_low"]) for r in data["history"])
        high = sold["high"] + sum(work_of(r["delivered"], weights) for r in data["history"])
        if not area:
            stops.add("NO_STOCK")
        if not high:
            stops.add("NO_WORK")
        if fair and area and high:
            terms = [(w * int(r["stock_area"]), int(r[k]) * area) for r in ref for w, k in ((low, "work_low"), (high, "work_high"))]
            ratios["need"] = {"low_ppm": min(floor_ppm(*t) for t in terms), "high_ppm": max(ceil_ppm(*t) for t in terms)}
    if cost and fair:
        prices = [Ratio(int(r["price"]["numerator"]), int(r["price"]["denominator"])) for r in ref]
        top, bottom = max(prices), min(prices)
        ratios["price"] = {"low_ppm": floor_ppm(cost["low"].n * top.d, cost["low"].d * top.n), "high_ppm": ceil_ppm(cost["high"].n * bottom.d, cost["high"].d * bottom.n)}
    for name, r in ratios.items():
        if r:
            lo, hi = bands[name + "_low_ppm"], bands[name + "_high_ppm"]
            if r["low_ppm"] > hi:
                found.add(name.upper() + "_HIGH")
            if r["high_ppm"] < lo:
                found.add(name.upper() + "_LOW")
            if r["low_ppm"] >= lo and r["high_ppm"] <= hi:
                found.add(name.upper() + "_IN_BAND")
    state = ("UNKNOWN" if stops else
             "CAPACITY_REVIEW" if "CAPACITY_SHORT" in found else
             "TIMING_REVIEW" if {"PAYERS_SHORT", "RECEIPTS_ON_HOLD"} <= found else
             "DISTRIBUTION_REVIEW" if {"PAYERS_SHORT", "FREE_ELSEWHERE"} <= found else
             "TIGHT_REVIEW" if {"PAYERS_SHORT", "NEED_HIGH", "PRICE_LOW"} <= found and "BALANCES_IDLE" not in found else
             "LOOSE_REVIEW" if {"BALANCES_IDLE", "NEED_LOW", "PRICE_HIGH"} <= found and "PAYERS_SHORT" not in found else
             "IN_BAND" if {"NEED_IN_BAND", "PRICE_IN_BAND"} <= found and not found & {"PAYERS_SHORT", "BALANCES_IDLE"} else "MIXED")
    last, streak = data["last"], 0
    if state.endswith("_REVIEW"):
        streak = last["streak"] + 1 if last and seconds(last["end"]) == start and last["state"] == state else 1
    least = policy["price_rule"]["min_groups"]
    return {"state": state, "streak": streak, "stops": sorted(stops), "findings": sorted(found), "stocks": written(stock), "work": written(sold),
            "price": written(cost), "demand": written(wants), "ratios": ratios,
            "publishable": bool(sold and sold["buyers"] >= least["buyer"] and sold["providers"] >= least["provider"])}


def compare(a, b):
    """LQO-029"""
    if any(a[k] != b[k] for k in ("policy_digest", "start", "end")):
        return "not-comparable"
    if a["input_digest"] != b["input_digest"]:
        return "different-evidence"
    return "agree" if canonical(a["result"]) == canonical(b["result"]) else "conflict"


def check_observation(record, policy, data=None):
    """LQO-027 for a received observation, after its signatures. Whoever holds the input also repeats the calculation."""
    core.check_record(record, "wwap.liquidity-observation")
    need((record["revision"] == "1") == (record["previous"] is None), "BINDING_MISMATCH", "first revision")
    need(record["policy_digest"] == digest(policy) and seconds(record["end"]) - seconds(record["start"]) == policy["cut_seconds"], "BINDING_MISMATCH", "another policy or cut")
    if data is not None:
        need(record["input_digest"] == digest(data) and (record["start"], record["end"]) == (data["start"], data["end"]), "BINDING_MISMATCH", "another input")
        need(canonical(record["result"]) == canonical(observe(policy, data)), "BINDING_MISMATCH", "another result")
