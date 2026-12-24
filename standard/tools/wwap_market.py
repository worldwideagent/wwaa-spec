"""The rules of WWAP Market as short, readable Python. The text in market.md decides. Standard library only."""
import datetime
from collections import defaultdict

import wwap_core as core
import wwap_trade as trade
from wwap_core import Refused, canonical, digest, raw_digest, seconds

MILLION, DAY = 1000000, 86400
TIME_TO_OBJECT = 2 * DAY
RULES = ("first", "lowest-price", "draw", "evidence")
DRAWN = ("wwap:call-draw/1", "wwap:evidence-choice/1")
NAMES = {n: {r["name"] for r in core._load(f"registries/{n}.json")["entries"]} for n in ("refund-rules", "uses", "events")}


def need(condition, code, detail):
    if not condition:
        raise Refused(code, detail)


def ascending(values):
    return all(a < b for a, b in zip(values, values[1:]))


def without(record, *names):
    return {k: v for k, v in record.items() if k not in names}


def fits_an_amount(number):
    """WIR-006"""
    need(number < 10 ** 38, "MALFORMED", "more than 38 digits")
    return str(number)


# 1 Calls
def check_call(call, definitions=None, profiles=DRAWN):
    """MKT-001 to MKT-003 and MKT-011. Returns the size of the call and the money that a hold for it needs.
    definitions holds the extensions under a URI that this reader implements (WIR-005), and profiles those of MKT-036 that it has for a draw and for evidence."""
    core.check_record(call, "wwap.call", definitions=definitions)
    size, settle, rule = len(canonical(without(call, "signatures"))), call.get("settle"), call["rule"]
    need(size <= 4096 and len(call["title"].encode()) <= 120 and len(call["summary"].encode()) <= 1000, "MALFORMED", "size")
    need(sum(int(call[k]["size"]) for k in ("test", "details") if k in call) <= core.MOST_BYTES, "MALFORMED", "files")
    need(ascending(call["topics"]) and ascending(call.get("open_to", [])), "MALFORMED", "order")
    need(ascending([(m["criterion"], m["issuer"]) for m in call.get("must_show", [])]), "MALFORMED", "order of must_show")
    need(int(call["max_price"]["amount"]) > 0, "MALFORMED", "max_price")
    hold = fits_an_amount(call["slots"] * int(call["max_price"]["amount"]))
    begin, close, end = (seconds(call[k]) for k in ("issued_at", "offers_close", "decide_by"))
    need(begin < close < end <= begin + 90 * DAY, "BINDING_MISMATCH", "instants")
    known, keeper = "open_to" in call or "must_show" in call, call["record_keeper"]
    need(known or settle and keeper is not None, "BINDING_MISMATCH", "strangers need an order and a record keeper")
    need(keeper != call["issuer"], "BINDING_MISMATCH", "the issuer keeps the record")
    if settle:
        need(settle["arbiter"] not in (call["issuer"], call["decider"], settle["event_by"]), "BINDING_MISMATCH", "the arbiter has another part")
        need(settle["arbiter"] is None or settle["decide_within_seconds"] >= DAY, "BINDING_MISMATCH", "the arbiter has less than a day")
        fair = settle["arbiter"] is not None and settle["object_within_seconds"] >= TIME_TO_OBJECT and (settle["if_silent"], settle["if_undecided"]) == ("release", "payee")
        need(fair or settle["event_by"] not in (call["issuer"], call["decider"]), "BINDING_MISMATCH", "the issuer judges and the worker cannot object")
        need(settle["event"] in NAMES["events"], "UNSUPPORTED_CRITICAL", "event")
    need(call["refund"] in NAMES["refund-rules"] and set(call["usage"]) <= NAMES["uses"], "UNSUPPORTED_CRITICAL", "refund or usage")
    need(call["rail"] in core.RAILS, "UNSUPPORTED_CRITICAL", "rail")
    need(call["rail"] != "none" and (keeper is None) == (core.RAILS[call["rail"]]["record_keeper"] == "provider"), "BINDING_MISMATCH", "rail")
    need(keeper is not None or not call["held"], "BINDING_MISMATCH", "nobody can hold the money")
    choose, draw = rule["choose"], rule.get("draw")
    need(choose in RULES, "UNSUPPORTED_CRITICAL", "rule")
    need(set(DRAWN[:1] if draw else ()) | set(DRAWN if choose == "evidence" else ()) <= set(profiles), "UNSUPPORTED_CRITICAL", "MKT-036: this reader makes no draw or reads no evidence")
    need(call["slots"] <= rule["max_offers"] and rule["min_offers"] <= rule["max_offers"] and (choose != "first" or rule["min_offers"] == 1), "BINDING_MISMATCH", "numbers")
    need(draw is None if choose == "first" else draw is not None or choose == "lowest-price", "BINDING_MISMATCH", "draw")
    need(draw is None or draw["issuer"] not in (call["issuer"], call["decider"]), "BINDING_MISMATCH", "the drawer is independent")
    need((choose == "evidence") == ("policy_digest" in rule), "BINDING_MISMATCH", "policy")
    need(known or choose not in ("draw", "evidence"), "BINDING_MISMATCH", "free names would win")
    return {"size": size, "hold": hold}


def check_files(call, objects):
    """MKT-004: the bytes that came with the call."""
    named = {call[k]["digest"]: int(call[k]["size"]) for k in ("test", "details") if k in call}
    need({raw_digest(o): len(o) for o in objects} == named, "BINDING_MISMATCH", "other files")


def check_consents(call, offer, order, consents, notices):
    """MKT-005 with TRD-008. consents maps a person to the two lists that it signed, for the arbiter also to its statement. A notice about this call does the same for the judge and the arbiter, and either of the two is enough. One of the arbiter without its statement counts as missing, and so does one that its issuer has withdrawn (TRD-010)."""
    settle, gone = call["settle"], {(n["issuer"], n["subject"]) for n in notices if n["kind"] == "withdrawn"}
    agreed = {who: c for who, c in consents.items() if who != settle["arbiter"] or c.get("statement")}
    for n in notices:
        core.check_record(n, "wwap.notice")
        trade.check_members(n)
        if n["kind"] == "confirmed" and n["subject"] == digest(call) and n["issuer"] in (settle["event_by"], settle["arbiter"]) and (n["issuer"], digest(n)) not in gone:
            if n["issuer"] == settle["arbiter"]:
                statement = n.get("extensions", {}).get(trade.STATED)
                if statement is None or n["issuer"] in agreed:
                    continue
                judged = {call["issuer"], call["decider"], settle["event_by"]} | ({call["rule"]["draw"]["issuer"]} if call["rule"].get("draw") else set())
                trade.check_statement(statement, n["issuer"], judged, call["record_keeper"])
            agreed[n["issuer"]] = dict(trade.duties(order, n["issuer"]), by_notice=True)
    trade.check_order(order, agreed, offer["terms"]["payees"], under_a_call=True)


# 2 Offers
def parties(call):
    """MKT-007 and MKT-033: everyone with another part in the call. Nobody of them offers, and their manifests travel with the call."""
    settle, draw = call.get("settle"), call["rule"].get("draw")
    return ({call["issuer"], call["decider"], call["record_keeper"]} | ({settle["event_by"], settle["arbiter"]} if settle else set()) | ({draw["issuer"]} if draw else set())) - {None}


def proven(call, worker, presentation, permissions, at, ended=()):
    """MKT-007: the entries of must_show that a worker proves. permissions came with the presentation, and ended holds the digests of those that their issuer has withdrawn."""
    def passes(check, *given):
        try:
            check(*given)
            return True
        except Refused:
            return False
    core.check_record(presentation, "wwap.presentation")
    trade.check_members(presentation)
    sent = {digest(core.check_record(p, "wwap.attestation")): p for p in permissions}
    if presentation["issuer"] != worker or not passes(trade.check_presentation, presentation, sent, call["decider"], call["call_id"], at):
        return []
    return [m for m in call.get("must_show", ()) if any(passes(trade.check_licence, p, [m["issuer"]], m["criterion"], d in ended, at, at, 0) for d, p in sent.items())]


def check_offer(call, offer, at, shown=(), withdrawn=False):
    """MKT-006 and MKT-007 for one quote. shown holds the entries of must_show that the worker proved. withdrawn is true after a withdrawal of the call."""
    core.check_record(offer, "wwap.quote", core.EXTENSIONS + ("call/1", "order/1"))
    terms, ext, worker = offer["terms"], offer.get("extensions", {}).get("call/1"), offer["issuer"]
    need("call/1" in offer.get("critical_extensions", []) and core.fits(ext, "call/1"), "MALFORMED", "call/1")
    need(seconds(at) < seconds(call["offers_close"]), "NOT_CURRENT", "too late")
    need(not withdrawn, "NOT_AVAILABLE", "the call was withdrawn")
    need(worker not in parties(call), "NOT_AUTHORIZED", "this party has another part in the call")
    need(worker in call.get("open_to", [worker]) and all(m in shown for m in call.get("must_show", ())), "NOT_AUTHORIZED", "not open to this worker")
    need(offer["request_digest"] == digest(call) and offer["caller"] == call["issuer"] and offer["service_id"] == call["call_id"], "BINDING_MISMATCH", "another call")
    price, most = offer["price"], call["max_price"]
    need((price["asset_id"], price["exponent"]) == (most["asset_id"], most["exponent"]), "ASSET_MISMATCH", "asset")
    asked, limit = int(price["amount"]), int(most["amount"])
    need(asked <= limit and (asked == limit or call["rule"]["choose"] == "lowest-price"), "BINDING_MISMATCH", "price")
    need(sum(int(p["amount"]) for p in terms["payees"]) == asked, "BINDING_MISMATCH", "payees")
    need(seconds(offer["expires_at"]) >= seconds(call["decide_by"]) and ext["replaces"] is None, "BINDING_MISMATCH", "period")
    need(offer["selected_profiles"] == call["required_profiles"], "UNSUPPORTED_PROFILE", "profiles")
    need(set(call["usage"]) <= set(terms["rights"]), "BINDING_MISMATCH", "rights")
    need(terms["deliver_within_seconds"] <= call["deliver_within_seconds"] and terms["refund"] == call["refund"], "BINDING_MISMATCH", "delivery or refund")
    need(offer["rail"] == call["rail"] and offer["record_keeper"] == (call["record_keeper"] or worker), "BINDING_MISMATCH", "payment")
    need(not terms["documents"], "BINDING_MISMATCH", "terms of its own")
    need(("order/1" in offer["extensions"]) == ("settle" in call), "BINDING_MISMATCH", "settlement")


def check_order(call, order, worker, deliver_within_seconds):
    """MKT-008 for the order behind an offer, with the worker and the delivery time of that offer. The rules of WWAP Trade for every order come on top."""
    settle, end = call["settle"], seconds(call["decide_by"])
    need((order["issuer"], order["caller"], order["rail"], order["record_keeper"]) == (worker, call["issuer"], call["rail"], call["record_keeper"] or worker), "BINDING_MISMATCH", "other parties than in the offer")
    need(order["goods"] == call["test"], "BINDING_MISMATCH", "goods")
    need(all(order[k] == settle[k] for k in ("object_within_seconds", "arbiter", "decide_within_seconds", "if_undecided")), "BINDING_MISMATCH", "dispute")
    need(seconds(order["confirm_by"]) >= end and seconds(order["expires_at"]) >= end, "BINDING_MISMATCH", "ends too early")
    work = {s["slice_id"] for s in order["slices"] if s["role"] != "source"}
    for s in order["slices"]:
        source = s["role"] == "source"
        wanted = "used" if source else settle["event"], settle["event_by"], settle["if_silent"]
        need((s["event"], s["event_by"], s["if_silent"]) == wanted, "BINDING_MISMATCH", "event")
        need(seconds(s["deadline"]) == end + deliver_within_seconds + settle["judge_within_seconds"], "BINDING_MISMATCH", "deadline")
        need(not source or work & set(s["depends_on"]), "BINDING_MISMATCH", "a share without work")
        need(s["payee"] not in (settle["event_by"], settle["arbiter"]), "BINDING_MISMATCH", "a judge is paid by the result")


def judge_states(call, until, arrives, passes):
    """MKT-008: what the judge states about work that arrives at this instant. until is the deadline of the slice that applies then."""
    in_time = seconds(arrives) < seconds(until) - call["settle"]["judge_within_seconds"]
    return {"result": "met" if passes and in_time else "not-met"}


def check_entry(call, offer, entry):
    """MKT-009: what a worker checks in the entry that it gets."""
    core.check_record(entry, "wwap.offer-entry")
    need((entry["issuer"], entry["call_digest"], entry["offer_digest"]) == (call["decider"], digest(call), digest(offer)), "BINDING_MISMATCH", "entry for something else")


class OfferList:
    """MKT-003, MKT-009 and MKT-037 at the decider. Offers that keep MKT-007 arrive one by one."""

    def __init__(self, call):
        self.rule, self.close, self.entries, self.known = call["rule"], seconds(call["offers_close"]), [], {}
        self.withdrawn, self.decided, self.back = False, False, set()

    def _closed(self, at):
        return seconds(at) >= self.close or self.rule["choose"] == "first" and len(self.entries) == self.rule["max_offers"]

    def offer(self, name, worker, price, at, firm=True):
        """firm is false for an offer with subject-to-availability/1."""
        if name in self.known:
            return
        need(seconds(at) < self.close and worker not in [w for w, _ in self.known.values()], "NOT_CURRENT", "too late, or another offer of this worker has an entry")
        need(not self.withdrawn, "NOT_AVAILABLE", "the call was withdrawn")
        if len(self.entries) == self.rule["max_offers"]:
            dearest = max(self.entries, key=lambda e: (e["price"], e["number"]))
            need(int(price) < dearest["price"], "NOT_AVAILABLE", "the list is full")      # only lowest-price has different prices
            self.entries.remove(dearest)
        self.known[name] = worker, firm
        self.entries.append({"offer": name, "number": len(self.known), "price": int(price), "code": None})

    def withdraw_offer(self, name, by, at):
        worker, firm = self.known.get(name, (None, True))
        need(not firm, "BINDING_MISMATCH", "a firm or unknown offer")
        need(by == worker, "NOT_AUTHORIZED", "somebody else")
        if name in self.back:                # the same notice again, WIR-043
            return
        need(not self._closed(at), "NOT_CURRENT", "the list is closed")
        self.back.add(name)
        for e in self.entries:
            if e["offer"] == name:
                e["code"] = "NOT_AVAILABLE"

    def withdraw_call(self, at):
        need(self.withdrawn or not self.decided, "NOT_CURRENT", "after the result")
        self.withdrawn = True

    def result(self, at):
        self.decided = True

    def view(self):
        return {"entries": [{"number": str(e["number"]), "offer": e["offer"], "code": e["code"]} for e in self.entries], "full": len(self.entries) == self.rule["max_offers"]}


# 3 Choosing
def secret_digest(secret, call_id):
    return raw_digest(secret + call_id.encode("ascii"))


def ticket(secret, name):
    """MKT-019. name is the digest of an offer, or the word newcomer."""
    return raw_digest(b"wwap.ticket/1\0" + secret + name.encode("ascii"))


def kept_places(slots, newcomer_ppm, newcomer_ticket):
    """MKT-024, first step: the places for unknown workers."""
    u = int(newcomer_ticket.split(":")[1][:16], 16) * MILLION >> 64
    m = slots * newcomer_ppm
    return m // MILLION + (u < m % MILLION)


def rank(call, offers, secret=None, policy=None):
    """MKT-011, MKT-012 and MKT-024. offers holds those that count: {"digest", "number", "price", "known", "score_ppm"}."""
    choose = call["rule"]["choose"]
    if len(offers) < call["rule"]["min_offers"]:
        return []
    lot = {o["digest"]: ticket(secret, o["digest"]) for o in offers} if secret is not None else {}
    by_ticket = sorted(offers, key=lambda o: lot.get(o["digest"], ""))
    if choose == "first":
        order = sorted(offers, key=lambda o: int(o["number"]))
    elif choose == "lowest-price":
        order = sorted(offers, key=lambda o: (int(o["price"]), lot.get(o["digest"], ""), int(o["number"])))
    elif choose == "draw":
        order = by_ticket
    else:
        order = [o for o in by_ticket if not o["known"]][:kept_places(call["slots"], policy["newcomer_ppm"], ticket(secret, "newcomer"))]
        rest = [o for o in by_ticket if o not in order]
        while rest:
            least = max(o["score_ppm"] for o in rest) - policy["near_ppm"]
            order += [o for o in rest if o["score_ppm"] >= least]
            rest = [o for o in rest if o["score_ppm"] < least]
    return [o["digest"] for o in order]


def check_instant(call, result, withdrawn=False):
    """MKT-013: recorded_at. The list closes early only for the rule first, as soon as it is full."""
    at, full = seconds(result["recorded_at"]), len(result["entries"]) == call["rule"]["max_offers"]
    need(at < seconds(call["decide_by"]) and (withdrawn or call["rule"]["choose"] == "first" and full or at >= seconds(call["offers_close"])), "NOT_CURRENT", "recorded_at")


def check_result(call, result, offers, secret=None, policy=None, withdrawn=False, entry=None):
    """MKT-012, MKT-013 and MKT-016: repeat the decision. offers maps the digest of an offer to its "price" and to the "code", "known", "score_ppm" and "evidence_digest" that this reader finds. secret comes from the draw, and entry is one that this reader holds."""
    core.check_record(result, "wwap.call-result")
    rule, rows = call["rule"], result["entries"]
    need(result["issuer"] == call["decider"] and result["call_digest"] == digest(call), "BINDING_MISMATCH", "result of another call")
    numbers = {e["offer_digest"]: int(e["number"]) for e in rows}
    need(ascending([int(e["number"]) for e in rows]) and len(numbers) == len(rows), "MALFORMED", "order")
    full = len(rows) == rule["max_offers"]
    need(len(rows) <= rule["max_offers"], "BINDING_MISMATCH", "more entries than the list takes")
    check_instant(call, result, withdrawn)
    for e in rows:
        need(all(e[k] == offers[e["offer_digest"]][k] for k in ("code", "score_ppm", "evidence_digest")), "BINDING_MISMATCH", "code or score")
    need((result["draw_digest"] is None) == ("draw" not in rule or not result["ranking"]), "BINDING_MISMATCH", "draw")
    counting = [{**offers[e["offer_digest"]], "digest": e["offer_digest"], "number": e["number"], "score_ppm": e["score_ppm"]} for e in rows if e["code"] is None]
    nobody = withdrawn or "draw" in rule and secret is None
    need(result["ranking"] == ([] if nobody else rank(call, counting, secret, policy)), "BINDING_MISMATCH", "the rule gives another ranking")
    if entry is not None:
        name, number = entry["offer_digest"], int(entry["number"])
        mine = int(offers[name]["price"]), number
        pushed_out = rule["choose"] == "lowest-price" and full and all((int(offers[o]["price"]), n) < mine for o, n in numbers.items())
        need(numbers[name] == number if name in numbers else pushed_out, "BINDING_MISMATCH", "an entry is missing or has another number")


class Drawer:
    """MKT-018 at the party that draws. It has one secret, which it made for one caller and one call_id."""

    def __init__(self, identity, asked_by, call_id, secret):
        self.identity, self.asked_by, self.call_id, self.secret, self.done = identity, asked_by, call_id, secret, None

    def draw(self, call, offer_list, at):
        core.check_record(offer_list, "wwap.offer-list")
        wanted = call["rule"].get("draw", {})
        need(wanted.get("issuer") == self.identity and wanted["secret_digest"] == secret_digest(self.secret, self.call_id), "BINDING_MISMATCH", "not the drawer or not this secret")
        need((call["issuer"], call["call_id"]) == (self.asked_by, self.call_id), "BINDING_MISMATCH", "the secret was made for somebody else")
        need(offer_list["issuer"] == call["decider"] and offer_list["call_digest"] == digest(call), "BINDING_MISMATCH", "list of another call")
        need(ascending([o["offer_digest"] for o in offer_list["offers"]]), "MALFORMED", "order")
        need(seconds(at) >= seconds(call["offers_close"]), "NOT_CURRENT", "offers can still arrive")
        need(self.done in (None, digest(offer_list)), "OPERATION_KEY_CONFLICT", "this secret was used for another list")
        self.done = digest(offer_list)

    def view(self):
        return {"list_digest": self.done}


def check_draw(call, offer_list, draw, result):
    """MKT-013 and MKT-018: whether an offer list, a draw and a result of one call belong together."""
    for record, kind in ((offer_list, "wwap.offer-list"), (draw, "wwap.draw"), (result, "wwap.call-result")):
        core.check_record(record, kind)
        need(record["call_digest"] == digest(call), "BINDING_MISMATCH", "another call")
    listed, wanted = [(o["offer_digest"], o["evidence_digest"]) for o in offer_list["offers"]], call["rule"]["draw"]
    need(ascending([o for o, _ in listed]), "MALFORMED", "order")
    need(offer_list["issuer"] == result["issuer"] == call["decider"] and draw["issuer"] == wanted["issuer"], "BINDING_MISMATCH", "issuer")
    need(secret_digest(core.unb64(draw["secret"]), call["call_id"]) == wanted["secret_digest"], "BINDING_MISMATCH", "secret")
    need(draw["list_digest"] == digest(offer_list) and result["draw_digest"] == digest(draw), "BINDING_MISMATCH", "another list or draw")
    need(all((e is not None) == (call["rule"]["choose"] == "evidence") for _, e in listed), "BINDING_MISMATCH", "evidence without a rule for it")
    need(sorted((e["offer_digest"], e["evidence_digest"]) for e in result["entries"] if e["code"] is None) == listed, "BINDING_MISMATCH", "other offers or evidence")
    need(sorted(result["ranking"]) == [o for o, _ in listed], "BINDING_MISMATCH", "ranking")


def entitled(slots, ranking, ended):
    """MKT-014. ended holds the offers whose purchase ended without a charge."""
    places, out = slots, []
    for offer in ranking:
        if len(out) == places:
            break
        out.append(offer)
        places += offer in ended
    return [o for o in out if o not in ended]


def has_ended(offer, acceptance, record):
    """MKT-014: whether this record proves that the purchase of an entitled offer ended without a charge."""
    core.check_record(acceptance, "wwap.acceptance")
    if record["type"] not in ("wwap.operation", "wwap.receipt", "wwap.hold"):
        return False
    core.check_record(record, record["type"])
    if record["issuer"] != offer["record_keeper"] or acceptance["quote_digest"] != digest(offer) or record["acceptance_digest"] != digest(acceptance):
        return False
    if record["type"] == "wwap.operation":
        return record["state"] == "refused"
    if record["type"] == "wwap.receipt":
        return record["charged"]["amount"] == record["still_chargeable"]["amount"] == "0"
    return all(s["held"] == s["released"] == "0" for s in record["slices"])


def set_aside(call, quote, results, at, ended=(), offer=None, accepted=()):
    """MKT-015 and MKT-020: the check in the step that sets the money aside. results holds every result of this call that this party has. ended holds the offers whose place is free under MKT-014, or under what replaces it in this call. offer is the one that a final quote replaces. accepted holds the offers with another acceptance, of themselves or of their final quote."""
    ext = quote["extensions"]["call/1"]
    if ext["replaces"] is None:
        need(quote["request_digest"] == digest(call), "BINDING_MISMATCH", "another call")
        name = digest(quote)
    else:
        need(offer is not None and digest(offer) == ext["replaces"] and offer["request_digest"] == digest(call), "BINDING_MISMATCH", "the replaced offer is missing")
        changed = ("quote_id", "request_digest", "issued_at", "expires_at", "signatures", "extensions")
        same = without(quote["extensions"], "call/1") == without(offer["extensions"], "call/1") and ext["setup_since"] == offer["extensions"]["call/1"]["setup_since"]
        need(same and without(quote, *changed) == without(offer, *changed) and seconds(quote["expires_at"]) >= seconds(call["decide_by"]), "BINDING_MISMATCH", "final quote")
        name = ext["replaces"]
    need(len({digest(r) for r in results}) == 1, "BINDING_MISMATCH", "one result")
    result = results[0]
    need(result["issuer"] == call["decider"] and result["call_digest"] == digest(call), "BINDING_MISMATCH", "result of another call")
    check_instant(call, result, withdrawn=not result["ranking"])       # without a ranking the call can have been withdrawn
    need(not result["ranking"] or sorted(result["ranking"]) == sorted(e["offer_digest"] for e in result["entries"] if e["code"] is None), "BINDING_MISMATCH", "ranking and entries")
    need(seconds(at) < seconds(call["decide_by"]), "QUOTE_EXPIRED", "too late")
    need(name in entitled(call["slots"], result["ranking"], ended), "QUOTE_EXPIRED", "not entitled")
    need(name not in accepted, "OPERATION_KEY_CONFLICT", "accepted before")


def is_held(call, hold):
    """MKT-017: whether the hold that came with a call shows that its money is set aside. hold is None when none came."""
    if hold is None:
        return False
    core.check_record(hold, "wwap.hold")
    wanted = {"issuer": call["record_keeper"], "caller": call["issuer"], "subject": digest(call), "acceptance_digest": None, "state": "confirmed"}
    amount = str(call["slots"] * int(call["max_price"]["amount"]))
    return all(hold[k] == v for k, v in wanted.items()) and [(s["until"], s["held"]) for s in hold["slices"]] == [(call["decide_by"], amount)]


class CallHold(trade.Reserve):
    """MKT-017 at the record keeper of a call that is held."""

    def __init__(self, call):
        super().__init__(call["slots"] * int(call["max_price"]["amount"]), call["decide_by"])
        self.paid, self.chosen = {}, False

    def _finish(self):
        self.final, self.returned, self.held = True, self.returned + self.held, 0

    def tick(self, at):
        if seconds(at) >= seconds(self.until):
            self._finish()

    def take(self, purchase, price, at):
        """price is what the issuer pays of this purchase."""
        self.tick(at)
        need(not self.final, "QUOTE_EXPIRED", "the call has ended")
        need(int(price) <= self.held, "FUNDS_NOT_AVAILABLE", "hold")
        self.held, self.released, self.paid[purchase], self.chosen = self.held - int(price), self.released + int(price), int(price), True

    def purchase_ended(self, purchase, at):
        self.tick(at)
        price = 0 if self.final else self.paid.pop(purchase, 0)
        self.held, self.released = self.held + price, self.released - price

    def withdraw_call(self, at):
        """MKT-003. A purchase shows that the decider has signed the result."""
        self.tick(at)
        need(not self.chosen, "NOT_CURRENT", "after the result")
        self._finish()

    def empty_ranking(self, at):
        self.tick(at)
        self._finish()


# 4 Evidence
def check_policy(policy):
    """MKT-021"""
    core.check_record(policy, "wwap.evidence-policy")
    need(ascending(policy["criteria"]) and ascending([o["identity"] for o in policy["observers"]]), "MALFORMED", "order")
    need(policy["prior_passes"] < policy["prior_owners"], "BINDING_MISMATCH", "prior")


def observations_in(content):
    """MKT-022: the content of an answer of the service observations. Returns the observations by their digests, and the jobs for score()."""
    body, found, jobs = core.parse(content), [], {}
    need(core.fits(body, "body.submit-reply"), "MALFORMED", "not in the form of a reply to Submit")
    for r in body["records"]:
        if r.get("type") == "wwap.observation":
            found.append(digest(core.check_record(r, "wwap.observation")))
        elif r.get("type") in ("wwap.acceptance", "wwap.order"):
            core.check_record(r, r["type"])
            workers = [r["audience"]] if r["type"] == "wwap.acceptance" else sorted({s["payee"] for s in r["slices"]})
            jobs[digest(r)] = {"caller": r["caller"], "workers": workers, "issued_at": r["issued_at"]}
    return {"observations": found, "jobs": jobs}


def score(policy, worker, observations, given_by, jobs, as_of, setup_since=None):
    """MKT-022 and MKT-023. given_by names for each observation who gave it to the decider. jobs maps the digest of an acceptance or order to {"caller", "workers", "issued_at"}."""
    owners, window, now, newest = {o["identity"]: o["owner"] for o in policy["observers"]}, policy["window_seconds"], seconds(as_of), {}
    for o, giver in zip(observations, given_by):
        name = o["acceptance_digest"] or o["order_digest"]
        job, key = jobs.get(name), (o["issued_at"], digest(o))
        if (job and giver == o["issuer"] and o["issuer"] in owners and job["caller"] == o["issuer"] and o["subject"] == worker and worker in job["workers"]
                and o["criterion"] in policy["criteria"] and seconds(o["issued_at"]) <= now and (name not in newest or key > newest[name][0])):
            newest[name] = key, o
    by_owner, used = defaultdict(list), []
    for name, ((_, own_digest), o) in newest.items():
        age, passed = now - seconds(jobs[name]["issued_at"]), o["result"] == "pass"
        if (o["result"] == "unresolved" or {"same-owner", "related-person", "paid-by-subject"} & set(o["relations"]) or not 0 <= age < window
                or passed and setup_since is not None and now - age < seconds(setup_since)):
            continue
        used.append(own_digest)
        by_owner[owners[o["issuer"]]].append((window - age, passed))
    known, passes, total = len(by_owner) >= policy["min_owners"], 0, 0      # P and T of the text
    for rows in by_owner.values() if known else ():
        greatest = max(w for w, _ in rows)
        total += greatest
        passes += greatest * sum(w for w, good in rows if good) // sum(w for w, _ in rows)
    value = MILLION * (passes + policy["prior_passes"] * window) // (total + policy["prior_owners"] * window)
    return {"known": known, "owners": len(by_owner), "score_ppm": value, "evidence_digest": raw_digest(canonical(sorted(used)))}


def counts(shown):
    """MKT-025: whether a reader can count a score as it is shown."""
    return all(shown.get(k) is not None for k in ("policy_digest", "as_of"))


# 5 Budgets
def check_budget(budget):
    """MKT-026"""
    core.check_record(budget, "wwap.budget")
    need(ascending([m["identity"] for m in budget["members"]]) and ascending(budget.get("tests", [])) and ascending(budget.get("judges", [])), "MALFORMED", "order")
    need(int(budget["per_period"]["amount"]) > 0, "MALFORMED", "per_period")
    fits_an_amount(budget["periods"] * int(budget["per_period"]["amount"]))


def allotments(budget, q):
    """MKT-027: what each member gets in period q."""
    amount, weights, n = int(budget["per_period"]["amount"]), [int(m["weight"]) for m in budget["members"]], len(budget["members"])
    k = amount - sum(amount * w // sum(weights) for w in weights)
    order = [(q * k + i) % n for i in range(n)]
    shares = dict(zip(order, trade.split(amount, [weights[i] for i in order])))
    return [shares[i] for i in range(n)]


class Budget:
    """MKT-026 to MKT-030 and MKT-038 at the record keeper. Every method is one durable step, in the order of the calls."""

    def __init__(self, budget):
        self.b, self.started, self.uses, self.lapsed, self.last = budget, 0, {}, 0, budget["periods"]
        self.names = [m["identity"] for m in budget["members"]]
        self.left = {n: {} for n in self.names}      # member -> period -> amount
        self.hold = trade.Reserve(budget["periods"] * int(budget["per_period"]["amount"]), self._until())

    def _until(self):
        """The end of the last carried period."""
        length = datetime.timedelta(seconds=(self.last + self.b["carry_periods"]) * self.b["period_seconds"])
        return (core.instant(self.b["starts_at"]) + length).strftime("%Y-%m-%dT%H:%M:%SZ")

    def tick(self, at):
        now = (seconds(at) - seconds(self.b["starts_at"])) // self.b["period_seconds"]
        while self.started <= now and self.started < self.last:
            for name, share in zip(self.names, allotments(self.b, self.started)):
                self.left[name][self.started] = share
            self.started += 1
        for lots in self.left.values():
            for old in [q for q in lots if q + self.b["carry_periods"] < now]:
                self.lapsed += lots.pop(old)
        self._show()
        self.hold.final = not self.last or now >= self.last + self.b["carry_periods"]

    def _show(self):
        if not self.hold.final:
            self.hold.released = self._used()
            self.hold.returned = self.lapsed + (self.b["periods"] - self.last) * int(self.b["per_period"]["amount"])
            self.hold.held = sum(sum(lots.values()) for lots in self.left.values()) + (self.last - self.started) * int(self.b["per_period"]["amount"])

    def _used(self):
        return sum(u["amount"] - u["returned"] for u in self.uses.values())

    def use(self, purchase, member, caller, provider, price, amount, at, test=None, order=None, ready=True, set_aside=False):
        """price is money. order has the members of the order that MKT-038 reads, ready is false with subject-to-availability/1, and set_aside is true when the price was set aside before."""
        self.tick(at)
        amount = int(amount)
        if purchase in self.uses and (self.uses[purchase]["member"], self.uses[purchase]["amount"]) == (member, amount):
            return
        need(member in self.left and caller == member and provider != member, "NOT_AUTHORIZED", "member")
        need(purchase not in self.uses, "OPERATION_KEY_CONFLICT", "another use for this acceptance exists")
        need(self.started and not set_aside, "NOT_CURRENT", "before the start, or too late")
        need((price["asset_id"], price["exponent"]) == (self.b["per_period"]["asset_id"], self.b["per_period"]["exponent"]), "ASSET_MISMATCH", "asset")
        cost = int(price["amount"])
        need(0 < amount <= cost * self.b["pays_ppm"] // MILLION, "BINDING_MISMATCH", "above the part that the budget pays")
        need("tests" not in self.b or test in self.b["tests"], "BINDING_MISMATCH", "test")
        need("judges" not in self.b or order and self._judged(order, member), "BINDING_MISMATCH", "judges")
        need(ready, "NOT_AVAILABLE", "the provider has not set capacity aside")
        need(amount <= sum(self.left[member].values()), "FUNDS_NOT_AVAILABLE", "allotment")
        parts, rest = {}, amount
        for q in sorted(self.left[member]):                # the oldest first
            parts[q] = min(rest, self.left[member][q])
            self.left[member][q] -= parts[q]
            rest -= parts[q]
        self.uses[purchase] = {"member": member, "price": cost, "amount": amount, "parts": parts, "returned": 0, "back": 0, "decided": 0}

    def _judged(self, order, member):
        """MKT-038"""
        judges, slices = self.b["judges"], order["slices"]
        unpaid = {member} | {s["event_by"] for s in slices}
        return (all(s["event_by"] in judges and s["event_by"] != member and s["payee"] not in unpaid and s["if_silent"] == "return" for s in slices)
                and order["arbiter"] in [None] + judges and order["arbiter"] not in unpaid and order["if_undecided"] == "caller")

    def settlement(self, purchase, to_payee, at):
        """MKT-038. to_payee is null when the settlement moves a deadline. WWAP Trade decides the rest."""
        self.tick(at)
        need("judges" not in self.b or purchase not in self.uses or not int(to_payee or 0), "NOT_AUTHORIZED", "only a judge pays out")

    def come_back(self, purchase, returned_in_total, at):
        """MKT-029. returned_in_total is what the whole purchase has returned or left unused so far, as its receipt shows."""
        self.uses[purchase]["back"] = int(returned_in_total)
        self._give_back(self.uses[purchase], at)

    def paid_for_a_decision(self, purchase, amount, at):
        """MKT-029 with TRD-042. The receipt does not show this payment."""
        self.uses[purchase]["decided"] += int(amount)
        self._give_back(self.uses[purchase], at)

    def _give_back(self, u, at):
        self.tick(at)
        due = min(u["price"], u["back"] + u["decided"]) * u["amount"] // u["price"] - u["returned"]
        u["returned"] += due
        for q in sorted(u["parts"], reverse=True):         # the newest first
            back = min(due, u["parts"][q])
            u["parts"][q] -= back
            due -= back
            if q in self.left[u["member"]]:
                self.left[u["member"]][q] += back
            else:
                self.lapsed += back

    def withdraw_budget(self, at):
        """MKT-030: periods that have not started are cancelled."""
        self.tick(at)
        self.last = self.started
        self.hold.until = self._until()
        self.tick(at)

    def view(self):
        self._show()
        left = {n: sum(lots.values()) for n, lots in self.left.items()}
        allotted = self._used() + self.lapsed + sum(left.values())
        assert allotted == self.started * int(self.b["per_period"]["amount"])
        return {"periods_started": self.started, "allotted": str(allotted), "used": str(self._used()), "lapsed": str(self.lapsed), "left": {n: str(v) for n, v in left.items()}, "hold": self.hold.view()}


def check_account(account):
    """MKT-029"""
    core.check_record(account, "wwap.budget-account")
    allotted, used, lapsed, left = (int(account[k]) for k in ("allotted", "used", "lapsed", "left"))
    need(allotted == used + lapsed + left, "BINDING_MISMATCH", "sums")
    p = account["purchase"]
    if p is not None:
        need(account["member"] is not None, "BINDING_MISMATCH", "the whole budget reports no single purchase")
        need(0 <= int(p["amount"]) - int(p["returned"]) <= used, "BINDING_MISMATCH", "purchase")


# 6 Boards and messages
def page(received, at, topic, after, maximum):
    """MKT-031: the largest page that keeps both limits. received holds the calls in the order in which the board got them, each with its "position" and "ended"."""
    listed = [c for c in received if not c["ended"] and seconds(at) < seconds(c["offers_close"]) and topic in [None] + c["topics"]]
    if after is not None:
        listed = [c for c in listed if int(c["position"]) > int(after)]
    out = {"as_of": at, "calls": [], "after": after, "more": False}
    for n, c in enumerate(listed[:maximum], 1):
        longer = {**out, "calls": out["calls"] + [{k: c[k] for k in ("digest", "title", "max_price", "slots", "choose", "offers_close")}], "after": c["position"], "more": n < len(listed)}
        if len(canonical(longer)) > 16384:
            break
        out = longer
    return out


def check_key(record, delegation):
    """MKT-034: one operation of a working key that signs a call or a budget, as WIR-022 and TRD-014 check it. Returns the amount that it puts on hold."""
    money = record["per_period"] if record["type"] == "wwap.budget" else record["max_price"]
    times = record["periods"] if record["type"] == "wwap.budget" else record["slots"] if record["held"] else 0
    amount = str(int(money["amount"]) * times)
    trade.allowed(delegation, ["spend"], {**money, "amount": amount}, record["record_keeper"])
    return {"on_hold": amount}


def obliges(record):
    """MKT-035: whether this record alone obliges somebody to work, whatever the text in it says. The hold of a call or a budget names no acceptance (TRD-010)."""
    core.check_record(record, record["type"])
    return (record["type"], record.get("state")) in (("wwap.operation", "accepted"), ("wwap.hold", "confirmed")) and record["acceptance_digest"] is not None


# 8 Conformance
def is_about_these(claim, index):
    """MKT-036 with WIR-049: whether a claim is about this document and these vectors. index has the bytes of vectors/index.json."""
    return (claim["document"], claim["document_version"], claim["vectors"]) == ("WWAP-MARKET", 1, raw_digest(index))
