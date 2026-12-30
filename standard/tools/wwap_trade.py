"""The money and state rules of WWAP Trade as short, readable Python. The text in trade.md decides."""

import datetime
import hashlib

from wwap_core import DAY, SKEW, Refused, charges, delegated_limit, fits, instant, names as is_digest_of

LONGEST_GAP = datetime.timedelta(seconds=300)
MORE_TIME = datetime.timedelta(seconds=3600)
ONE_DAY, TWO_DAYS = 86400, 172800
LONGEST_WAY_OUT = datetime.timedelta(days=10)


def _n(text):
    return int(text)


def _current(start, end, at):
    """WIR-009 for a receiver: the start can lie a little in its future."""
    if instant(start) - instant(at) > SKEW or instant(at) >= instant(end):
        raise Refused("NOT_CURRENT", "period")


def _text(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def moved(date, pauses, last=None):
    """WIR-057: a date that does not lie before the beginning of a pause moves by the length of the pause, and by one hour more when it did not get the hour in the 86,400 seconds before.
    last is the end of the pause that gave it the hour last. Return the date and the new last."""
    for since, until in pauses:
        if until - since > LONGEST_GAP and date >= since:
            more = last is None or until - last >= DAY
            date, last = date + (until - since) + more * MORE_TIME, until if more else last
    return date, last


def _noted(at):
    """WIR-057: a note made at this instant lets only earlier dates pass."""
    return instant(at) - datetime.timedelta(seconds=1)


def _move(item, member, pauses):
    """Move one date of a dict and remember beside it when it got the hour last."""
    if item[member]:
        item[member], item[member + " hour"] = moved(item[member], pauses, item.get(member + " hour"))


def allowed(delegation, purposes, money, keeper):
    """WIR-022 for one amount, without the total. delegation is null when identity keys signed."""
    if delegation is None:
        return
    entry = delegated_limit(delegation, {"price": money, "record_keeper": keeper}) or {"max_per_operation": "0"}
    if not set(purposes) <= set(delegation["purposes"]) or _n(money["amount"]) > _n(entry["max_per_operation"]):
        raise Refused("NOT_AUTHORIZED", "working key")


# Shares
def split(amount, weights):
    """TRD-040. The weights are in the order of the terms."""
    total = sum(weights)
    if not total:
        return [0] * len(weights)
    shares = [amount * w // total for w in weights]
    first = sorted(range(len(weights)), key=lambda i: (-(amount * weights[i] % total), i))
    for i in first[:amount - sum(shares)]:
        shares[i] += 1
    return shares


# The members of one record that have to fit each other
def _unit_fits(claim):
    """TRD-039: an exponent belongs to money and to nothing else."""
    word = claim["unit"] in ("job", "person", "hour", "item")
    return (word or ":" in claim["unit"]) if claim["exponent"] is None else not word and fits(claim["unit"], "asset_id")


def _slice_fits(s):
    known = {"waiting": s["result"] is None, "stated": s["result"] is not None, "stopped": True, "final": s["result"] is not None and s["held"] == "0"}
    return known[s["state"]] and (s["until"] is None) == (s["state"] == "final")


def _hold_fits(r):
    alone = r["acceptance_digest"] is None
    return (_n(r["revision"]) >= 1 and (r["revision"] == "1") == (r["previous"] is None) and all(_slice_fits(s) for s in r["slices"])
            and not (alone and (len(r["slices"]) != 1 or r["slices"][0]["slice_id"] != "all"
                                or r["state"] not in ("confirmed", "finished") or r["slices"][0]["state"] not in ("waiting", "final"))))


def _round_fits(r):
    """TRD-031: the count asset has no rate, and the three instants follow each other."""
    dates = [instant(r[m]) for m in ("closes_at", "decide_by", "give_up_at")]
    return r["count_asset"]["asset_id"] not in [x["asset_id"] for x in r["rates"]] and dates == sorted(set(dates))


def _rises(items):
    return items == sorted(set(items))


CHOSEN, STATED = "arbiter-from/1", "arbiter-statement/1"
EXTENSIONS = {"arbiters/1": ("wwap.request",), CHOSEN: ("wwap.order",), STATED: ("wwap.order-consent", "wwap.notice")}  # only CHOSEN is critical, and always


def _extension_fits(record, name, value):
    """TRD-051 and TRD-052: the form of the three extensions about an arbiter."""
    if not fits(value, name) or (name in record.get("critical_extensions", [])) != (name == CHOSEN):
        return False
    if name == STATED:
        return _rises([t["identity"] for t in value["ties"]]) and all(_rises(t["relations"]) for t in value["ties"])
    return name == CHOSEN or _rises(value)


MEMBERS = {
    "wwap.order": lambda r: r["arbiter"] is not None or CHOSEN not in r.get("extensions", {}),
    "wwap.work-terms": lambda r: (r["share_ppm"] == 0) == (r["payees"] == []),
    "wwap.hold": _hold_fits,
    "wwap.settlement": lambda r: (r["to_payee"] is None) == (r["to_caller"] is None) != (r["deadline"] is None),
    "wwap.offline-payment": lambda r: (r["sequence"] == "1") == (r["previous"] is None),
    "wwap.payment": lambda r: "pay-out/1" not in r.get("extensions", {}) or (r["payee"], r["for"]) == (r["record_keeper"], None),
    "wwap.payment-presented": lambda r: (r["total"] is None) == (r["paid"] is None),
    "wwap.observation": lambda r: (r["acceptance_digest"] is None) != (r["order_digest"] is None),
    "wwap.attestation": lambda r: all(_unit_fits(c) for c in r["claims"]),
    "wwap.funding-round": _round_fits,
}


def check_members(record):
    """What the schema of a record cannot express, as far as the record alone shows it."""
    for name in ("events", "records"):
        if record.get(name, []) != sorted(record.get(name, [])):
            raise Refused("MALFORMED", "order of " + name)
    rates = [r["asset_id"] for r in record.get("rates", [])]
    if rates != sorted(set(rates)):
        raise Refused("MALFORMED", "order of rates")
    if record["type"] == "wwap.presentation" and instant(record["expires_at"]) - instant(record["issued_at"]) > datetime.timedelta(seconds=600):
        raise Refused("MALFORMED", "period")
    if record["type"] == "wwap.payment" and "pay-out/1" in record.get("extensions", {}) and not (
            fits(record["extensions"]["pay-out/1"], "pay-out/1") and "pay-out/1" in record.get("critical_extensions", ())):
        raise Refused("MALFORMED", "pay-out/1")
    if record["type"] == "wwap.offline-payment" and len(record["signatures"]) != 1:
        raise Refused("MALFORMED", "one signature")
    for name, value in record.get("extensions", {}).items():
        if record["type"] in EXTENSIONS.get(name, ()) and not _extension_fits(record, name, value):
            raise Refused("MALFORMED", name)
    if not MEMBERS.get(record["type"], lambda r: True)(record):
        raise Refused("BINDING_MISMATCH", "members do not fit each other")


# 1 Published work
def check_before_use(item, modules, notices, marked=()):
    """TRD-003: whether an item needs review although the marks may not have reached every item yet. marked lists those that have one."""
    above, known = set(), {item}
    while known - above:
        above |= known
        known = {source for one in above if one in modules for source in modules[one]["sources"]}
    chain = {one: work for one, work in modules.items() if one in above}
    return item in marked or item in needs_review(chain, notices)


def needs_review(modules, notices):
    """TRD-003. modules maps a digest to {"issuer", "sources"}. Return the digests to check again."""
    mine = [n for n in notices if n["subject"] in modules and modules[n["subject"]]["issuer"] == n["issuer"]]
    withdrawn = {n.get("digest"): n for n in mine if n["kind"] == "withdrawn"}
    undone = {n["subject"] for n in notices if n["kind"] == "reinstated" and n["subject"] in withdrawn
              and withdrawn[n["subject"]]["issuer"] == n["issuer"]}
    marked = {n["subject"] for n in mine if n["kind"] in ("corrected", "withdrawn") and n.get("digest") not in undone - {None}}
    review = set()
    while True:
        more = {d for d, m in modules.items() if d not in review and (marked | review) & set(m["sources"])}
        if not more:
            return sorted(review)
        review |= more


def notices_about(work, notices):
    """TRD-003: what the issuer returns when somebody sends its work back."""
    found, more = set(), {work["digest"], *work["sources"]}
    while more:
        more = {n["digest"] for n in notices if n["subject"] in more} - found
        found |= more
    return sorted(found)


def source_share(total_sales, share_ppm, already_paid):
    """TRD-005: what is due now, on the running total. Sales that were quoted together can have paid too much, and later ones set it off."""
    return max(0, total_sales * share_ppm // 1000000 - already_paid)


def source_charges(payees, listed):
    """TRD-005, point 5: the value of charge/1, or None when the whole price is charged. source is null for a payee who is not paid for a source."""
    amounts = [p["amount"] if p["source"] in [None, *listed] else "0" for p in payees]
    return amounts if amounts != [p["amount"] for p in payees] else None


# 2 Orders
def people(order):
    """Everyone whom the order names."""
    return {order["caller"], order["issuer"], order["arbiter"], *(s[who] for s in order["slices"] for who in ("payee", "event_by"))} - {None}


def duties(order, who):
    """TRD-008: the slices that are paid to a person and those whose event it states."""
    return {"slice_ids": [s["slice_id"] for s in order["slices"] if s["payee"] == who], "events": [s["slice_id"] for s in order["slices"] if s["event_by"] == who]}


def _agreed_by_terms(order, terms, at):
    """TRD-008: the people for whom current work-terms stand in for a consent. The shares of all these terms are added."""
    given, parts, due = {}, {}, 0
    for s in order["slices"]:
        if s["role"] == "source":
            given[s["payee"]] = given.get(s["payee"], 0) + _n(s["amount"])
    for t in terms:
        if order["record_keeper"] not in t["record_keepers"] or t["accept_until"] is not None and instant(at) > instant(t["accept_until"]):
            return set()
        share, weights = source_share(_n(order["price"]["amount"]), t["share_ppm"], 0), sum(_n(p["weight"]) for p in t["payees"])
        due += share
        for p in t["payees"]:
            parts[p["identity"]] = parts.get(p["identity"], 0) + share * _n(p["weight"]) // weights
    if sum(given.get(who, 0) for who in parts) < due or any(given.get(who, 0) < part for who, part in parts.items()):
        return set()
    return {who for who in parts if not duties(order, who)["events"] and all(s["role"] == "source" for s in order["slices"] if s["payee"] == who)}


def _keeps_to(order, model, who, at):
    """TRD-049: whether an order differs from the model only in what the rule allows."""
    free = ("order_id", "caller", "goods", "price", "slices", "confirm_by", "issued_at", "expires_at", "signatures")

    def form(o):
        """What has to be equal. None stands for the caller."""
        person = lambda name: None if name == o["caller"] else name
        return ({k: v for k, v in o.items() if k not in free}, o["price"]["asset_id"], o["price"]["exponent"],
                [{**{k: v for k, v in s.items() if k not in ("amount", "deadline")}, "payee": person(s["payee"]), "event_by": person(s["event_by"])} for s in o["slices"]])
    mine = lambda o: [_n(s["amount"]) for s in o["slices"] if s["payee"] == who]
    last = lambda o: max(instant(s["deadline"]) for s in o["slices"])
    return (form(order) == form(model) and instant(at) < instant(model["expires_at"]) and _n(order["price"]["amount"]) <= _n(model["price"]["amount"])
            and all(now >= least for now, least in zip(mine(order), mine(model))) and last(order) <= last(model))


def _agreed_by_model(order, models, notices, at):
    """TRD-049: the people whose notice about a model order stands in for a consent. models maps the digest of each model to it."""
    gone = {(n["issuer"], n["subject"]) for n in notices if n["kind"] == "withdrawn"}
    return {n["issuer"] for n in notices if n["kind"] == "confirmed" and n["subject"] in models and (n["issuer"], n["digest"]) not in gone and _keeps_to(order, models[n["subject"]], n["issuer"], at)}


def check_statement(statement, arbiter, judged, keeper):
    """TRD-052: the extension of an arbiter in its consent, or in its notice about a call. judged are the persons about whose order it would decide, and keeper is the record keeper. It can name others too."""
    if statement is None:
        raise Refused("NOT_AUTHORIZED", "the arbiter has not stated its ties")
    ties = {t["identity"]: t["relations"] for t in statement["ties"]}
    if not (judged | {keeper}) - {arbiter, None} <= set(ties):
        raise Refused("BINDING_MISMATCH", "a person is missing")
    if any("none-known" in relations and len(relations) > 1 for relations in ties.values()):
        raise Refused("BINDING_MISMATCH", "no tie, and a tie")
    if any("same-owner" in ties[who] for who in judged - {arbiter}):
        raise Refused("BINDING_MISMATCH", "the arbiter is one of the persons that it would judge")


def chosen_by(order, under_a_call=False):
    """TRD-051: from whom the arbiter comes. An order that does not say caller counts as one whose seller chose it."""
    if order["arbiter"] is None:
        return None
    return "caller" if under_a_call or order.get("extensions", {}).get(CHOSEN) == "caller" else "issuer"


def check_arbiter(order, under_a_call=False):
    """TRD-007 and TRD-051, as far as the order shows it. Two names of one person look like two persons here, and no check can change that."""
    if order["arbiter"] is None:
        return
    if order["arbiter"] in people(dict(order, arbiter=None)):
        raise Refused("BINDING_MISMATCH", "the arbiter has another part in the order")
    if order["decide_within_seconds"] < ONE_DAY:
        raise Refused("BINDING_MISMATCH", "the arbiter has less than a day")
    silence_pays = order["if_undecided"] == "payee" or any(s["if_silent"] == "release" and s["event_by"] != order["caller"] for s in order["slices"])
    if silence_pays and chosen_by(order, under_a_call) != "caller":
        raise Refused("BINDING_MISMATCH", "the seller alone chose the arbiter, and its silence would pay")


def before_acceptance(order, accepted):
    """TRD-009 and TRD-051 for the caller. accepted is arbiters/1 of its own request, or null when it named nobody. Return what its software shows about the arbiter."""
    choice = chosen_by(order)
    if choice == "caller" and order["arbiter"] not in (accepted or ()):
        raise Refused("BINDING_MISMATCH", "the caller did not name this arbiter")
    check_arbiter(order)
    silence = {"release": "payee", "return": "caller"}
    return {"chosen_by": choice, "nobody_decides": choice and {
        "with_an_event": order["if_undecided"], "without_an_event": {s["slice_id"]: silence[s["if_silent"]] for s in order["slices"]}}}


def check_order(order, consents, payees=None, terms=(), at=None, models=None, notices=(), under_a_call=False):
    """TRD-006 to TRD-008, TRD-049, TRD-051 and TRD-052. consents maps a person to the two lists it signed, for the arbiter also to its statement. payees are those of the quote.
    terms are the work-terms, and models the model orders, that came in place of consents. notices are those that the record keeper holds.
    In an order under a call the arbiter can agree by a notice. Whoever reads the notice checks the statement in it."""
    slices, sums = order["slices"], {}
    names = [s["slice_id"] for s in slices]
    if names != sorted(set(names)):
        raise Refused("MALFORMED", "slice order")
    if any(_n(s["amount"]) == 0 for s in slices) or sum(_n(s["amount"]) for s in slices) != _n(order["price"]["amount"]):
        raise Refused("BINDING_MISMATCH", "slices do not add up")
    done, waiting = set(), {s["slice_id"]: set(s["depends_on"]) for s in slices}
    while waiting:
        ready = [name for name, needs in waiting.items() if needs <= done]
        if not ready:
            raise Refused("BINDING_MISMATCH", "cycle or unknown slice")
        for name in ready:
            done.add(name)
            del waiting[name]
    check_arbiter(order, under_a_call)
    agreed = _agreed_by_terms(order, terms, at) | _agreed_by_model(order, models or {}, notices, at) - {order["arbiter"]}
    for s in slices:
        if instant(s["deadline"]) <= instant(order["confirm_by"]):
            raise Refused("BINDING_MISMATCH", "deadline")
        sums[s["payee"], s["role"]] = sums.get((s["payee"], s["role"]), 0) + _n(s["amount"])
    for who in sorted(people(order) - {order["issuer"], order["caller"]}):
        if who in consents:
            if {m: consents[who][m] for m in ("slice_ids", "events")} != duties(order, who):
                raise Refused("BINDING_MISMATCH", "consent to something else")
            if who == order["arbiter"] and not consents[who].get("by_notice"):
                check_statement(consents[who].get("statement"), who, people(order), order["record_keeper"])
        elif who not in agreed:
            raise Refused("NOT_AUTHORIZED", "someone did not agree")
    if payees is not None:
        shown = {}
        for p in payees:
            shown[p["identity"], p["role"]] = shown.get((p["identity"], p["role"]), 0) + _n(p["amount"])
        if shown != sums:
            raise Refused("BINDING_MISMATCH", "payees of the quote")


def longest_hold(order):
    """TRD-009: the latest instant at which money can still be held, as long as no pause and no settlement moves a deadline. The time before the first event of a dispute moves no date (TRD-016), so each slice counts once."""
    periods = len(order["slices"]) * order["decide_within_seconds"] if order["arbiter"] else 0
    last = max(instant(s["deadline"]) for s in order["slices"])
    return _text(last + datetime.timedelta(seconds=order["object_within_seconds"] + periods))


def latest_after(order, slice_id, deadline):
    """TRD-038: the latest instant of TRD-009 when a slice gets this later deadline while every slice still waits."""
    hold = Hold(order)
    more, moves = instant(deadline) - hold.slices[slice_id]["deadline"], hold._below([slice_id])
    return longest_hold(dict(order, slices=[dict(s, deadline=_text(instant(s["deadline"]) + more)) if s["slice_id"] in moves else s for s in order["slices"]]))


def check_buyer_key(delegation, revoked_at, first_hold):
    """TRD-011: the seller checks the key of the caller at the instant of the first revision of the hold."""
    _current(delegation["not_before"], delegation["expires_at"], first_hold)
    if revoked_at is not None and instant(revoked_at) <= instant(first_hold):
        raise Refused("NOT_AUTHORIZED", "revoked")


def order_receipt(slices, refunds):
    """TRD-010: the amounts in the receipt that goes with one revision of the hold. refunds were booked for this receipt under TRD-042."""
    total = lambda member: str(sum(_n(s[member]) for s in slices))
    return {"charged": total("released"), "still_chargeable": total("held"), "returned": str(sum(_n(r) for r in refunds))}


class Hold:
    """One hold at its record keeper. Every method is one durable decision, in the order of the calls."""

    def __init__(self, order):
        self.order, self.state, self.disputes, self.answers, self.owed = order, "reserved", {}, {}, []
        self.placed, self.past, self.offers = True, [], {}  # whether the order was stored, the disputes that have ended, and the newest settlement of each person for each slice
        self.dispute_ids, self.arbiter_left = {}, False  # the digest of each dispute that was taken, and whether the arbiter has withdrawn
        self.slices = {s["slice_id"]: {"terms": s, "held": _n(s["amount"]), "released": 0, "returned": 0, "final": False,
                                       "deadline": instant(s["deadline"]), "result": None, "ready": None, "stopped": None, "gaps": [], "met": None, "by": None}
                       for s in order["slices"]}

    # TRD-010
    def _until(self, name, s):
        if s["final"]:
            return None
        if s["stopped"]:
            own = [d["until"] for d in self.disputes.values() if name in d["slices"]]
            return max(own or [d["until"] for d in self.disputes.values() if name in self._below(d["slices"])])
        return s["ready"] if s["result"] else s["deadline"]

    def row(self, name):
        s, until = self.slices[name], self._until(name, self.slices[name])
        state = "final" if s["final"] else "stopped" if s["stopped"] else "stated" if s["result"] else "waiting"
        result = ("met" if s["met"] else "not-met") if s["final"] else s["result"]
        return [name, state, result, until and _text(until), str(s["held"]), str(s["released"]), str(s["returned"])]

    def view(self):
        return {"state": self.state, "slices": [self.row(name) for name in sorted(self.slices)]}

    def ask(self, issuer, at):
        self.tick(at)
        if not self.placed or issuer not in people(self.order):
            raise Refused("OPERATION_NOT_FOUND", "never stored, or not named in the order")

    # What time and the rules of TRD-014 do on their own
    def tick(self, at, noted=None):
        """noted is the newest note of WIR-057. A date that a pause can move has passed only when a note was made after it."""
        if self.state == "reserved" and instant(at) >= instant(self.order["confirm_by"]):
            self._return_all("lapsed")
        now = _noted(noted) if noted else instant(at)
        while self.state == "confirmed" and self.disputes and min(d["until"] for d in self.disputes.values()) <= now:
            dispute = min(self.disputes.values(), key=lambda d: (d["until"], d["id"]))
            self._apply(dispute["until"])
            for name in dispute["slices"]:  # TRD-016: without an event the slice goes on
                if self._has_event(name):
                    self.slices[name].update(result="met" if self.order["if_undecided"] == "payee" else "not-met", ready=dispute["until"], by="undecided")
            dispute["slices"] = []
            self._resume(dispute["until"])
        self._apply(now)

    def pause(self, begins, at):
        """WIR-057. For a slice that is stopped only the time of the arbiter moves now. The end of the stop shows what else moves."""
        self.tick(begins, begins)
        gap = [(instant(begins), instant(at))]
        for s in self.slices.values():
            if s["stopped"]:
                s["gaps"] += gap
            elif not s["final"]:
                _move(s, "deadline", gap)
                _move(s, "ready", gap)
        for d in self.disputes.values():
            _move(d, "until", gap)
            _move(d, "half", gap)
        self.tick(at, at)

    def _apply(self, now):
        if self.state != "confirmed":
            return
        free = [s for s in self.slices.values() if not s["final"] and not s["stopped"]]
        for s in free:
            if not s["result"] and now >= s["deadline"]:
                self._silence(s, s["deadline"])
        changed = True
        while changed:
            changed = False
            for s in free:
                needs = [self.slices[n] for n in s["terms"]["depends_on"]]
                ready = s["result"] and now >= s["ready"]
                if s["final"]:
                    continue
                if any(d["final"] and not d["met"] for d in needs):
                    self._finish(s, 0, False, "dependency")
                elif ready and s["result"] == "not-met":
                    self._finish(s, 0, False, s["by"])
                elif ready and all(d["final"] for d in needs):
                    self._finish(s, s["held"], True, s["by"])
                changed = changed or s["final"]
        if all(s["final"] for s in self.slices.values()):
            self.state = "finished"

    def _finish(self, s, to_payee, met, by):
        s.update(final=True, stopped=None, released=to_payee, returned=s["held"] - to_payee, held=0, met=met, by=by)

    def _return_all(self, state):
        for s in self.slices.values():
            self._finish(s, 0, False, state)
        self.state = state

    # TRD-011
    def confirm(self, at):
        self.tick(at)
        if self.state == "reserved":
            self.state = "confirmed"

    def close(self, at):
        self.tick(at)
        if self.state == "reserved":
            self._return_all("closed")

    def _slice(self, name):
        if name not in self.slices:
            raise Refused("BINDING_MISMATCH", "the order has no such slice")
        return self.slices[name]

    def _open_slice(self, name):
        if self.state != "confirmed" or self._slice(name)["final"]:
            raise Refused("NOT_CURRENT", "the slice is final")
        return self.slices[name]

    # TRD-014
    def event(self, slice_id, issuer, result, at, delegation=None, confirmed=True):
        """confirmed says whether this delegation is current for spending (WIR-021)."""
        self.tick(at)
        s = self._slice(slice_id)
        if s["terms"]["event_by"] != issuer:
            raise Refused("NOT_AUTHORIZED", "event")
        if self.state not in ("confirmed", "finished"):
            raise Refused("NOT_CURRENT", "the hold is not confirmed")
        if issuer == self.order["caller"] and result == "met":
            allowed(delegation, ("serve", "spend"), dict(self.order["price"], amount=s["terms"]["amount"]), self.order["record_keeper"])
            if not confirmed:
                raise Refused("BUSY", "the delegation was not confirmed since records were lost")
        dispute = next((d for d in self.disputes.values() if slice_id in d["slices"]), None)
        if dispute and not s["result"]:
            if self._carried(s, "deadline", instant(at))["deadline"] <= instant(at):
                return  # an open dispute alone moves no deadline
            self._hear(dispute, instant(at))
        self._state(s, result, at, "event")

    def _state(self, s, result, at, by):
        if not s["final"] and not s["result"]:
            s.update(result=result, by=by, ready=instant(at) + datetime.timedelta(seconds=self.order["object_within_seconds"]), seen=instant(at))
            self._apply(instant(at))

    # TRD-015, TRD-016 and TRD-044
    def _has_event(self, name):
        """TRD-014: silence is no event, and neither is a slice that its payee gave back."""
        return self.slices[name]["by"] == "event"

    def _below(self, names):
        """The named slices and all that depend on them."""
        names = set(names)
        while True:
            more = {n for n, s in self.slices.items() if n not in names and names & set(s["terms"]["depends_on"])}
            if not more:
                return names
            names |= more

    def _heard(self, stopped):
        return {self.order["caller"], self.order["issuer"]} | {self.slices[n]["terms"]["payee"] for n in stopped}

    def dispute(self, dispute_id, issuer, slice_ids, at, digest=None):
        self.tick(at)
        if dispute_id in self.dispute_ids:
            if digest is None or self.dispute_ids[dispute_id] != digest:
                raise Refused("OPERATION_KEY_CONFLICT", "another dispute has this dispute_id")
            return
        for name in slice_ids:
            self._slice(name)
        if self.order["arbiter"] is None or issuer not in {self.order["caller"]} | {s["terms"]["payee"] for s in self.slices.values()}:
            raise Refused("NOT_AUTHORIZED", "dispute")
        if self.state != "confirmed":
            raise Refused("NOT_CURRENT", "the hold is not confirmed")
        named = {n for d in self.disputes.values() for n in d["slices"]}
        if any(self._open_slice(n)["by"] == "undecided" or n in named for n in slice_ids):
            raise Refused("NOT_CURRENT", "an open dispute names it, or an undecided one has stated it")
        stopped = {n for n in self._below(slice_ids) if not self.slices[n]["final"]}
        heard = self._heard(stopped) - {issuer}
        self.dispute_ids[dispute_id] = digest
        self.disputes[dispute_id] = {"id": dispute_id, "issuer": issuer, "slices": list(slice_ids), "all": list(slice_ids), "begins": instant(at), "since": None, "heard": heard, "silent": set(heard)}
        self._time(self.disputes[dispute_id], instant(at))
        if any(self._has_event(n) for n in slice_ids):
            self.disputes[dispute_id]["since"] = instant(at)  # from here on it moves dates
        for name in stopped:
            self.slices[name]["stopped"] = self.slices[name]["stopped"] or instant(at)

    def _time(self, dispute, begins):
        """The time of the arbiter and the hearing begin, or begin again."""
        whole = datetime.timedelta(seconds=self.order["decide_within_seconds"])
        dispute.update(heard_from=begins, until=begins + whole, half=begins + whole / 2, again=set(), before={who: len(given) for (name, who), given in self.answers.items() if name == dispute["id"]})

    def _hear(self, dispute, now):
        """TRD-016: an event arrived for a named slice. The time of the arbiter begins again, and so does the hearing."""
        self._time(dispute, now)
        dispute.update(since=dispute["since"] or now, silent=dispute["heard"] | {dispute["issuer"]})

    def answer(self, dispute_id, issuer, digest, at):
        self.tick(at)
        given, dispute = self.answers.get((dispute_id, issuer), []), self.disputes.get(dispute_id)
        if digest in given:
            return
        if dispute is None:
            raise Refused("NOT_CURRENT", "the dispute has ended")
        if issuer not in dispute["heard"] | {dispute["issuer"]} and not any(s["released"] and s["terms"]["payee"] == issuer for s in self.slices.values()):
            raise Refused("NOT_AUTHORIZED", "answer")
        if len(given) - dispute["before"].get(issuer, 0) > (issuer in dispute["again"]) or issuer == dispute["issuer"] and instant(at) >= dispute["half"]:
            raise Refused("NOT_CURRENT", "answered before, or late evidence after half of the time")
        if issuer == dispute["issuer"]:  # everyone who answered before can answer once more
            dispute["again"] = {who for (name, who) in self.answers if name == dispute_id and self._answered(dispute, who)}
        self.answers[dispute_id, issuer] = given + [digest]
        dispute["silent"].discard(issuer)

    def _answered(self, dispute, who):
        """Whether this person has answered in the present hearing."""
        return len(self.answers.get((dispute["id"], who), [])) > dispute["before"].get(who, 0)

    def withdraw(self, issuer, at):
        """TRD-008 and TRD-052: after the money was reserved, only the arbiter can still withdraw its consent."""
        self.tick(at)
        self.arbiter_left = self.arbiter_left or issuer == self.order["arbiter"]

    def _end(self, dispute, results, now, by):
        for name, (to_payee, met) in results.items():
            self._finish(self.slices[name], to_payee, met, by)
        dispute["slices"] = [n for n in dispute["slices"] if not self.slices[n]["final"]]
        dispute["since"] = dispute.get("since") or dispute.get("begins")
        self._resume(now)

    def _resume(self, now):
        """The stop ends for every slice that no open dispute covers any more."""
        self.past += [dict(d, until=now) for d in self.disputes.values() if not d["slices"]]
        self.disputes = {i: d for i, d in self.disputes.items() if d["slices"]}
        still = self._below(n for d in self.disputes.values() for n in d["slices"])
        for name, s in self.slices.items():
            if not s["stopped"]:
                continue
            due = self._carried(s, "deadline", now, name in still)
            if name in still:  # silence counts when the deadline passed in a time that no dispute moves
                if not s["result"] and due["deadline"] <= now:
                    self._silence(s, due["deadline"])
                continue
            if s["by"] != "undecided":
                if "seen" in s and s["seen"] > s["stopped"]:  # the event arrived during the stop
                    s["ready"] = now + datetime.timedelta(seconds=self.order["object_within_seconds"])
                    if due["deadline"] <= s["seen"]:
                        self._silence(s, due["deadline"])
                        del s["seen"]
                elif s["ready"]:
                    s.update(self._carried(s, "ready", now))
                s.update(due)
            s.update(stopped=None, gaps=[])
        self._apply(now)

    def _silence(self, s, ready):
        s.update(result="met" if s["terms"]["if_silent"] == "release" else "not-met", ready=ready, by="silence")

    def _carried(self, s, date, now, hopeful=False):
        """TRD-015 and TRD-016: a date of a stopped slice, moved by everything until now. hopeful also counts open disputes that can still move dates."""
        name, spans = s["terms"]["slice_id"], []
        for begins, ends in sorted((d["since"] or d["begins"], min(d["until"], now)) for d in [*self.past, *self.disputes.values()]
                                   if (d["since"] or hopeful and d["slices"]) and d["begins"] >= s["stopped"] and name in self._below(d["all"])):
            if spans and begins <= spans[-1][1]:  # each instant counts once
                spans[-1] = spans[-1][0], max(ends, spans[-1][1])
            else:
                spans.append((begins, ends))
        out = {key: s[key] for key in (date, date + " hour") if key in s}
        for begins, ends in sorted(spans + [g for g in s["gaps"] if not any(a <= g[0] and g[1] <= b for a, b in spans)]):
            if (begins, ends) not in spans:
                _move(out, date, [(begins, ends)])
            elif out[date] > begins:
                out[date] += ends - begins
        return out

    def check_owed(self, owed):
        """TRD-017: a payee owes back at most what was released to it before this decision. owed covers all decisions."""
        for name in {o["from"] for o in owed}:
            paid = sum(s["released"] for s in self.slices.values() if s["terms"]["payee"] == name)
            if sum(_n(o["amount"]) for o in owed if o["from"] == name) > paid:
                raise Refused("BINDING_MISMATCH", "owed")
        if any(o["to"] != self.order["caller"] for o in owed):
            raise Refused("BINDING_MISMATCH", "owed")

    def decide(self, dispute_id, issuer, awards, at, owed=(), issued_at=None):
        self.tick(at)
        if issuer != self.order["arbiter"] or self.arbiter_left:
            raise Refused("NOT_AUTHORIZED", "arbiter")
        if dispute_id not in self.disputes:
            raise Refused("NOT_CURRENT", "dispute")
        dispute = self.disputes[dispute_id]
        if instant(issued_at or at) < dispute["heard_from"]:
            raise Refused("NOT_CURRENT", "signed before the dispute or the event in it")
        missing = dispute["silent"] | {o["from"] for o in owed if o["from"] != dispute["issuer"] and not self._answered(dispute, o["from"])}
        if missing and instant(at) < dispute["half"]:
            raise Refused("NOT_CURRENT", "not everyone was heard")
        if sorted(a["slice_id"] for a in awards) != sorted(dispute["slices"]) or any(
                _n(a["to_payee"]) + _n(a["to_caller"]) != self.slices[a["slice_id"]]["held"] for a in awards):
            raise Refused("BINDING_MISMATCH", "award")
        self.check_owed(self.owed + list(owed))
        self.owed += owed
        self._end(dispute, {a["slice_id"]: (_n(a["to_payee"]), a["met"]) for a in awards}, instant(at), "decision")

    # TRD-038
    def settle(self, issuer, slice_id, to_payee, to_caller, deadline, issued_at, expires_at, at, delegation=None):
        """One settlement record. It works when everyone whose record is needed has sent one with the same terms. delegation is that of the working key that signed it."""
        self.tick(at)
        s, caller, now, key = self._slice(slice_id), self.order["caller"], instant(at), (slice_id, issuer)
        offer, before = {"terms": (to_payee, to_caller, deadline), "issued_at": issued_at, "expires_at": expires_at}, self.offers.get(key)
        if offer == before:
            return
        payee, below = s["terms"]["payee"], [self.slices[n] for n in self._below([slice_id])]
        needed = {caller, payee} if deadline is None else {caller} | {b["terms"]["payee"] for b in below}
        if issuer not in needed:
            raise Refused("NOT_AUTHORIZED", "no say in this slice")
        self._open_slice(slice_id)
        _current(issued_at, expires_at, at)
        if before and instant(issued_at) <= instant(before["issued_at"]):
            raise Refused("NOT_CURRENT", "a later settlement of this person replaced it")
        allowed(delegation, ("spend",), dict(self.order["price"], amount=(to_payee if issuer == caller else to_caller) or "0"), self.order["record_keeper"])
        if deadline is None and _n(to_payee) + _n(to_caller) != s["held"]:
            raise Refused("BINDING_MISMATCH", "settlement")
        if deadline is not None and (s["stopped"] or s["result"] or instant(deadline) <= s["deadline"]):
            raise Refused("NOT_CURRENT", "deadline")
        self.offers[key] = offer
        agreed = {who for (name, who), o in self.offers.items() if name == slice_id and o["terms"] == offer["terms"] and now < instant(o["expires_at"])}
        dispute = next((d for d in self.disputes.values() if slice_id in d["slices"]), None)
        if deadline is not None:
            if needed <= agreed:
                later = instant(deadline) - s["deadline"]
                for b in below:
                    if not (b["final"] or b["stopped"] or b["result"]):
                        b["deadline"] += later
        elif needed <= agreed or issuer == caller and _n(to_caller) == 0 or issuer == payee and _n(to_payee) == 0 and not dispute:
            if needed <= agreed or issuer == caller or s["result"] == "met":
                self._end(dispute or {"slices": []}, {slice_id: (_n(to_payee), True)}, now, "settlement")
            else:
                self._state(s, "not-met", at, "settlement")


class Reserve:
    """TRD-010: a hold without an order. It has one slice, and the rules of its subject move the money."""

    def __init__(self, amount, until):
        self.until, self.final = until, False
        self.held, self.released, self.returned = amount, 0, 0

    def end(self, release):
        if not self.final:
            self.final, self.released, self.returned, self.held = True, self.held if release else 0, 0 if release else self.held, 0

    def view(self):
        result = ("met" if self.released else "not-met") if self.final else None
        return {"state": "finished" if self.final else "confirmed", "slices": [
            ["all", "final" if self.final else "waiting", result, None if self.final else self.until, str(self.held), str(self.released), str(self.returned)]]}


def _hold_follows(a, b):
    """TRD-010 and TRD-014: whether a later revision b can follow a in one history."""
    step = _n(b["revision"]) - _n(a["revision"])
    if step < 1 or a["acceptance_digest"] != b["acceptance_digest"] or a["caller"] != b["caller"]:
        return False
    if a["acceptance_digest"] is None:
        states = ("confirmed", "finished") if a["state"] == "confirmed" else ()
    else:
        states = {"reserved": ("reserved", "confirmed", "lapsed", "closed") + (("finished",) if step > 1 else ()),
                  "confirmed": ("confirmed", "finished")}.get(a["state"], ())
    later = {s["slice_id"]: s for s in b["slices"]}
    if b["state"] not in states or {s["slice_id"] for s in a["slices"]} != later.keys():
        return False
    for s1 in a["slices"]:
        s2 = later[s1["slice_id"]]
        if (a["acceptance_digest"] is not None and s1["state"] == s2["state"] == "waiting"
                and instant(s2["until"]) < instant(s1["until"])):
            return False
        if sum(_n(s1[m]) for m in ("held", "released", "returned")) != sum(_n(s2[m]) for m in ("held", "released", "returned")):
            return False
        if s1["state"] == "final" and s2 != s1:
            return False
        if a["acceptance_digest"] is not None and s2["state"] != "final" and (s2["released"] != "0" or s2["returned"] != "0"):
            return False
    return True


def hold_history(subject, issuer, holds, payees, who):
    """TRD-010: collect holds for one subject in any order. Return whether they are consistent and what the issuer owes who by the better history."""
    unique = {}
    for h in holds:
        if h["subject"] != subject or h["issuer"] != issuer or not _hold_fits(h) or sorted(s["slice_id"] for s in h["slices"]) != sorted(payees):
            raise Refused("BINDING_MISMATCH", "hold")
        unique[h["digest"]] = h
    by_rev = {}
    for d, h in unique.items():
        by_rev.setdefault(_n(h["revision"]), []).append(d)
    as_caller = any(h["caller"] == who for h in unique.values())

    def amounts(h):
        mine = h["slices"] if as_caller else [s for s in h["slices"] if payees[s["slice_id"]] == who]
        return tuple(sum(_n(s[m]) for s in mine) for m in ("released", "held", "returned"))

    better = lambda d: (-amounts(unique[d])[0], -amounts(unique[d])[1]) if as_caller else (amounts(unique[d])[0], amounts(unique[d])[1])
    heads, consistent = set(), True
    for rev in sorted(by_rev):
        if len(by_rev[rev]) > 1:
            consistent = False
        before, dropped = by_rev.get(rev - 1, []), set()
        for d in by_rev[rev]:
            h, prev = unique[d], unique[d]["previous"]
            if rev == 1:
                pass
            elif prev in unique:
                if _n(unique[prev]["revision"]) == rev - 1 and _hold_follows(unique[prev], h):
                    dropped.add(prev)
                else:
                    consistent = False
            elif before:
                consistent = False
            else:
                earlier = [e for e in heads if _n(unique[e]["revision"]) < rev]
                fits = [e for e in earlier if _hold_follows(unique[e], h)]
                if fits:
                    dropped.add(min(fits, key=better))
                elif earlier:
                    consistent = False
            heads.add(d)
        heads -= dropped
    released, held, returned = amounts(unique[max(heads, key=better)]) if heads else (0, 0, 0)
    return {"consistent": consistent, "owed": str(returned if as_caller else released), "held": str(held), "released": str(released), "returned": str(returned)}


# 5 First jobs
def check_trial(trial, order, signed_by):
    """TRD-030: the trial and the work order that it names. signed_by lists the identities that signed the trial."""
    if set(signed_by) != {trial["underwriter"], trial["worker"]}:
        raise Refused("SIGNATURE_INVALID", "underwriter and worker")
    pay = {s["event"]: s for s in order["slices"] if s["payee"] == trial["worker"]}
    sure, covered, owes = (_n(trial[m]["amount"]) for m in ("worker_pay_on_fail", "max_loss", "worker_owes_on_fail"))
    persons = [trial[who] for who in ("worker", "caller", "underwriter", "evaluator")]
    if (trial["evaluator"] in persons[:3] or order["arbiter"] in [None, *persons] or order["if_undecided"] != "payee" or order["object_within_seconds"] < TWO_DAYS
            or chosen_by(order) != "caller" or order["caller"] != trial["caller"] or any(s["depends_on"] for s in pay.values())
            or sum(s["payee"] == trial["worker"] for s in order["slices"]) != 2 or {e: s["if_silent"] for e, s in pay.items()} != {"delivered": "release", "approved": "return"}
            or any(s["event_by"] != trial["evaluator"] for s in pay.values()) or _n(pay["delivered"]["amount"]) != sure or sure > covered or owes > sure):
        raise Refused("BINDING_MISMATCH", "trial")


def check_cover(hold, trial_digest, trial, order):
    """TRD-030: what the caller checks before it accepts the work order."""
    wanted = {"issuer": order["record_keeper"], "subject": trial_digest, "acceptance_digest": None}
    if any(hold[m] != value for m, value in wanted.items()):
        raise Refused("BINDING_MISMATCH", "cover")
    if hold["state"] != "confirmed":
        raise Refused("NOT_CURRENT", "the cover has ended")
    if [s["held"] for s in hold["slices"]] != [trial["max_loss"]["amount"]]:
        raise Refused("BINDING_MISMATCH", "amount of the cover")


class Trial(Hold):
    """TRD-030: the hold of the work order, and beside it the hold of the cover at the same record keeper."""

    def __init__(self, trial, order, signed_by):
        check_trial(trial, order, signed_by)
        super().__init__(order)
        self.underwriter = trial["underwriter"]
        self.placed, self.cover = False, Reserve(_n(trial["max_loss"]["amount"]), order["confirm_by"])
        self.second = next(s["slice_id"] for s in order["slices"] if s["payee"] == trial["worker"] and s["event"] == "approved")

    def reserve(self, at):
        self.tick(at)
        self.placed = True

    def _heard(self, stopped):
        return super()._heard(stopped) | ({self.underwriter} if self.second in stopped else set())

    def _finish(self, s, to_payee, met, by):
        super()._finish(s, to_payee, met, by)
        if s["terms"]["slice_id"] == self.second:
            self.cover.end(not met and by in ("event", "decision"))

    def view(self):
        if self.state != "reserved":
            self.cover.until = self.row(self.second)[3]
        return {"order": super().view() if self.placed else None, "cover": self.cover.view()}


# 2.4 and 4 Free money at one record keeper
def check_allowance(allowance, signed_by, needed=("owner", "issuer")):
    """TRD-024. signed_by maps each signer to its delegation, or to null when identity keys signed."""
    purposes = {"owner": "spend", "issuer": "record-payment"}
    for member in needed:
        if allowance[member] not in signed_by:
            raise Refused("SIGNATURE_INVALID", member)
        key = signed_by[allowance[member]]
        if key and (purposes[member] not in key["purposes"] or instant(key["expires_at"]) < instant(allowance["present_by"])):
            raise Refused("NOT_AUTHORIZED", "working key")
    allowed(signed_by[allowance["owner"]], ("spend",), allowance["ceiling"], allowance["issuer"])
    if instant(allowance["present_by"]) <= instant(allowance["expires_at"]):
        raise Refused("BINDING_MISMATCH", "present_by")


class Accounts:
    """TRD-024, TRD-026 and TRD-042: the free money in one asset, and what its owners ordered. The receipt for a purchase is called "receipt of" and the digest of its acceptance."""

    def __init__(self, record_keeper, asset, free, receipts, obligations, decisions):
        self.keeper, self.asset, self.free = record_keeper, asset, {who: _n(a) for who, a in free.items()}
        self.receipts = {d: {n: _n(r[n]) for n in ("revision", "returned")} for d, r in receipts.items()}
        self.debts = {d: [[r["provider"], r["caller"], _n(r["charged"]) - _n(r["returned"])]] for d, r in receipts.items()}
        self.debts.update({d: [[o["debtor"], o["creditor"], _n(o["open"])]] for d, o in obligations.items()})
        self.debts.update({d: [[o["from"], o["to"], _n(o["amount"])] for o in x["owed"]] for d, x in decisions.items()})
        self.first, self.lowered = {d: rows[0][2] for d, rows in self.debts.items()}, []  # what was open at the beginning, and what lowered it since when
        self.payments, self.allowances, self.left, self.result = {}, {}, {}, None
        self.counted, self.revoked = {}, set()  # what counts towards the total of which working key, and the delegations that have ended
        self.purchases, self.taken, self.charged, self.closed, self.offline = {}, {}, {}, {}, {}
        self.outgoing, self.owes = {}, {}  # the payments out that wait, and what an owner owes after a bank took money back
        self.handed, self.pauses = {}, []  # the offline payments that arrived for each allowance, and the pauses of the record keeper

    def _check_key(self, delegation, money, at):
        """WIR-022 for one more amount, with everything that this key has spent here."""
        allowed(delegation, ("spend",), money, self.keeper)
        if delegation is None:
            return
        name, amount = delegation["delegation_id"], _n(money["amount"])
        if name in self.revoked:
            raise Refused("NOT_AUTHORIZED", "the delegation was revoked")
        if instant(at) >= instant(delegation.get("expires_at", "9999-12-31T00:00:00Z")):
            raise Refused("NOT_CURRENT", "delegation period")
        if amount and amount + sum(x for keys, x in self.counted.values() if name in keys) > _n(delegated_limit(delegation, {"price": money, "record_keeper": self.keeper})["max_total"]):
            raise Refused("NOT_AUTHORIZED", "total of the working key")

    def _take(self, who, money, delegation, item, at):
        """Money leaves the free part of an account, within the limits of a working key. item names what it is for."""
        amount = _n(money["amount"])
        if (money["asset_id"], money["exponent"]) != (self.asset["asset_id"], self.asset["exponent"]):
            raise Refused("ASSET_MISMATCH")
        self._check_key(delegation, money, at)
        if amount > self.free.get(who, 0):
            raise Refused("FUNDS_NOT_AVAILABLE")
        self.counted[item] = [set(), amount]
        self._signed_too(item, delegation)
        self.free[who] -= amount

    def _signed_too(self, item, delegation):
        """WIR-022: the amount counts for every key that signed the record, also later."""
        if delegation and item in self.counted:
            self.counted[item][0].add(delegation["delegation_id"])

    def revoke(self, delegation_id, at):
        self.revoked.add(delegation_id)
        self.result = "revoked"

    def _debt(self, payment):
        """TRD-042: the open claim that a payment names. The payment has to have the same two persons."""
        rows = [row for row in self.debts.get(payment["for"], ()) if row[0] == payment["issuer"]]
        if payment["for"] in self.debts and not rows:
            raise Refused("NOT_AUTHORIZED", "someone else owes this")
        row = next((row for row in rows if row[1] == payment["payee"]), None)
        if row is None or _n(payment["amount"]["amount"]) > row[2]:
            raise Refused("BINDING_MISMATCH", "payee or amount")
        return row

    def tick(self, at):
        """TRD-050: ten days after its end a payment out is refused, also when nobody knows what became of the money."""
        for payment in list(self.outgoing.values()):
            if instant(at) - instant(payment["expires_at"]) >= LONGEST_WAY_OUT:
                self.not_sent(payment["digest"], at)

    def not_sent(self, payment, at):
        """TRD-050: the record keeper has not sent the money and will not send it. The amount is free again and does not count for the working key."""
        name = next((n for n, p in self.outgoing.items() if p["digest"] == payment), None)
        if name is None:
            raise Refused("NOT_CURRENT", "nothing is set aside for this")
        order = self.outgoing.pop(name)
        self.free[order["issuer"]] += _n(order["amount"]["amount"])
        self.counted.pop(payment, None)
        self.payments[name], self.result = (payment, "refused"), "refused"

    def sent(self, paper, at):
        """TRD-050: the money of a payment out has left. paper is the wwap.paid-out."""
        self.tick(at)
        for name, payment in self.outgoing.items():
            if paper["for"] == payment["digest"]:
                if (paper["account"], paper["amount"]) != (payment["issuer"], payment["amount"]):
                    raise Refused("BINDING_MISMATCH", "account or amount")
                del self.outgoing[name]
                self.payments[name], self.result = (payment["digest"], "booked"), "booked"
                return
        raise Refused("NOT_CURRENT", "nothing is set aside for this")

    def taken_back(self, account, amount, at):
        """WIR-059: before its end a bank took back what this owner had paid in and could use. Nothing else changes."""
        paid = min(_n(amount["amount"]), self.free.get(account, 0))
        self.free[account] -= paid
        self.owes[account], self.result = self.owes.get(account, 0) + _n(amount["amount"]) - paid, None

    def pay(self, payment, at, delegation=None):
        self.tick(at)
        name = payment["issuer"], payment["payment_id"]
        if payment["record_keeper"] != self.keeper:
            raise Refused("BINDING_MISMATCH", "another record keeper")
        if name in self.payments and self.payments[name][0] != payment["digest"] or name in self.outgoing and self.outgoing[name] != payment:
            raise Refused("OPERATION_KEY_CONFLICT")
        if name in self.outgoing or name not in self.payments and "pay-out/1" in payment.get("extensions", {}) and instant(at) < instant(payment["expires_at"]):
            if name not in self.outgoing:
                self._take(payment["issuer"], payment["amount"], delegation, payment["digest"], at)
                self.outgoing[name] = payment
            self._signed_too(payment["digest"], delegation)
            self.result = None
            return
        if name not in self.payments:
            result = "refused" if instant(at) >= instant(payment["expires_at"]) else "booked"
            if result == "booked":
                self._book(payment, delegation, at)
            self.payments[name] = payment["digest"], result
        self._signed_too(payment["digest"], delegation)
        self.result = self.payments[name][1]

    def _book(self, payment, delegation, at):
        amount, debt = _n(payment["amount"]["amount"]), None if payment["for"] is None else self._debt(payment)
        self._take(payment["issuer"], payment["amount"], delegation, payment["digest"], at)
        self.free[payment["payee"]] = self.free.get(payment["payee"], 0) + amount
        if debt:
            debt[2] -= amount
            self.lowered.append((payment["for"], at, amount))
        if payment["for"] in self.receipts:
            receipt, bought = self.receipts[payment["for"]], self.counted.get(payment["for"].replace("receipt of ", ""))
            receipt.update(revision=receipt["revision"] + 1, returned=receipt["returned"] + amount)
            if bought:
                bought[1] -= amount  # WIR-022: what came back counts no longer

    def allow(self, allowance, signed_by, at):
        """The owner has signed. The record keeper sets the ceiling aside and signs too."""
        name = allowance["digest"]
        if name not in self.allowances:
            check_allowance(allowance, signed_by, ("owner",))
            self._take(allowance["owner"], allowance["ceiling"], signed_by[allowance["owner"]], name, at)
            self.allowances[name], self.left[name] = allowance, _n(allowance["ceiling"]["amount"])
        self._signed_too(name, signed_by.get(allowance["owner"]))
        self.result = "signed"

    def _ended(self, name):
        """The result of an acceptance that was charged or refused before, or None."""
        return "charged" if name in self.charged else "refused" if name in self.closed else None

    def _rival(self, acceptance):
        """The error code when the operation key was closed (WIR-054), or when another acceptance was taken for the same quote or operation key (WIR-041)."""
        scope = lambda a: (a["provider"], a["caller"], a["operation_key"])
        others = lambda known: [a for a in known.values() if a["digest"] != acceptance["digest"]]
        if any(scope(a) == scope(acceptance) for a in others(self.closed)):
            return "NOT_AUTHORIZED"
        return "OPERATION_KEY_CONFLICT" if any(a["quote"] == acceptance["quote"] or scope(a) == scope(acceptance) for a in others(self.taken)) else None

    def _bill(self, name):
        """The next revision of the receipt for an acceptance."""
        receipt = self.receipts.setdefault("receipt of " + name, {"revision": 0, "returned": 0})
        receipt["revision"] += 1

    def reserve(self, acceptance, at, delegation=None):
        """The price of an acceptance is set aside, once."""
        name = acceptance["digest"]
        if not self._ended(name) and name not in self.purchases:
            if self._rival(acceptance):
                raise Refused(self._rival(acceptance))
            self._take(acceptance["caller"], acceptance["price"], delegation, name, at)
            self.purchases[name] = self.taken[name] = acceptance
            self._bill(name)
        self._signed_too(name, delegation)
        self.result = self._ended(name) or "set-aside"

    def _charge(self, acceptance, answer):
        """The payees get what the answer asks for. Return the sum."""
        name, amounts = acceptance["digest"], charges({"terms": acceptance}, {"extensions": answer or {}})
        for payee, amount in zip(acceptance["payees"], amounts):
            self.free[payee["identity"]] = self.free.get(payee["identity"], 0) + amount
        self.charged[name], self.taken[name] = sum(amounts), acceptance
        self.debts["receipt of " + name] = [[acceptance["provider"], acceptance["caller"], sum(amounts)]]
        self._bill(name)
        if name in self.counted:
            self.counted[name][1] = sum(amounts)
        return sum(amounts)

    def _free(self, acceptance, kept=0):
        """What was set aside for this acceptance goes back to its caller, less what is kept."""
        if self.purchases.pop(acceptance["digest"], None):
            self.free[acceptance["caller"]] += _n(acceptance["price"]["amount"]) - kept

    def charge(self, acceptance, at, answer=None):
        """The answer of the provider arrives, and the amount set aside is charged. answer holds its extensions."""
        if acceptance["digest"] in self.purchases:
            self._free(acceptance, self._charge(acceptance, answer))
        self.result = self._ended(acceptance["digest"])

    def close(self, acceptance, at):
        """The caller closes the operation, and the record keeper signs the refusal."""
        name = acceptance["digest"]
        if not self._ended(name):
            if name in self.purchases:
                self._bill(name)
            self._free(acceptance)
            self.taken.pop(name, None)
            self.counted.pop(name, None)
            self.closed[name] = acceptance
        self.result = self._ended(name)

    def _chargeable(self, acceptance, delegation, signers, at):
        """TRD-026: whether this acceptance can still be charged. What was set aside for it was checked before."""
        if acceptance["digest"] in self.purchases:
            return True
        if acceptance["digest"] in self.closed or self._rival(acceptance):
            return False
        try:
            if delegation and delegation["delegation_id"] in signers:  # it counts with the ceiling
                self._check_key({**delegation, "limits": [dict(x, max_total=str(10 ** 38)) for x in delegation["limits"]]}, acceptance["price"], at)
            else:
                self._check_key(delegation, acceptance["price"], at)
        except Refused:
            return False
        return True

    def _open_at(self, debt, moment):
        """The part of a debt that was open at this instant."""
        return self.first[debt] - sum(amount for name, since, amount in self.lowered if name == debt and instant(since) <= instant(moment))

    def present(self, payment, at, named=None, answer=None, delegation=None):
        """TRD-026: an offline payment that keeps the rules of TRD-025 that it shows alone arrives. named is the record that pays names, answer the extensions of the answer, and delegation that of the working key that signed the acceptance."""
        name, allowance = payment["digest"], self.allowances.get(payment["allowance_digest"])
        if name in self.offline:
            self.result = self.offline[name]
            return
        if allowance is None or payment["pays"] != (named and named["digest"]):
            raise Refused("BINDING_MISMATCH", "unknown allowance, or unknown debt")
        kind, amount = named["type"] if named else None, _n(payment["amount"]["amount"])
        if kind == "wwap.obligation":
            good = (named["debtor"], named["creditor"]) == (allowance["owner"], payment["payee"]) and amount <= self._open_at(named["digest"], payment["issued_at"])
        elif kind == "wwap.acceptance":
            good = (named["provider"], named["caller"], named["record_keeper"], named["price"]) == (allowance["payee"], allowance["owner"], self.keeper, payment["amount"]) and named["digest"] not in self.charged
        else:
            good = kind is None
        if not good:
            raise Refused("BINDING_MISMATCH", "pays")
        late, signers = instant(at) >= self._last(allowance), self.counted[allowance["digest"]][0]
        self.offline[name] = "late" if late else "presented"
        if kind == "wwap.acceptance" and not late:
            if amount > self.left[allowance["digest"]]:
                del self.offline[name]
                raise Refused("BINDING_MISMATCH", "the rest of the ceiling is below the price")
            if self._chargeable(named, delegation, signers, at):
                charged = self._charge(named, answer)
                self.left[allowance["digest"]] -= charged
                self._free(named)
                keys = self.counted.pop(named["digest"], [{delegation["delegation_id"]} if delegation else set()])[0]
                self.counted[named["digest"]] = [keys - signers, charged]  # WIR-022: for a key of the allowance it counts once, with the ceiling
                self.offline[name] = "charged"
            else:
                self.closed[named["digest"]] = named  # it waits for the settlement, and the acceptance is never charged
        elif kind == "wwap.obligation" and not late:  # TRD-019: until the settlement the whole amount counts as paid
            self.lowered.append((named["digest"], payment["issued_at"], amount))
            for row in self.debts[named["digest"]]:
                row[2] = max(0, row[2] - amount)
        one = {"digest": name, "sequence": payment.get("sequence", "1"), "amount": payment["amount"]["amount"], "presented_at": at, "payee": payment["payee"],
               "lowered": len(self.lowered) - 1 if kind == "wwap.obligation" and not late else None}
        self.handed.setdefault(allowance["digest"], []).append({**one, **({"charged": str(self.charged[named["digest"]])} if self.offline[name] == "charged" else {})})
        self.result = self.offline[name]

    def pause(self, begins, at):
        self.pauses.append((begins, at))

    def _last(self, allowance):
        """The present_by that applies now (WIR-057)."""
        return moved(instant(allowance["present_by"]), [(instant(a), instant(b)) for a, b in self.pauses])[0]

    def list_open(self, owner, at):
        """WIR-055: the owner asks what is still open. Every allowance whose present_by has passed is settled first (TRD-026), also when nobody presented a payment."""
        for name, allowance in self.allowances.items():
            if name in self.left and instant(at) >= self._last(allowance):
                self._settle(allowance, at)
        mine = {name: str(self.left[name]) for name, allowance in sorted(self.allowances.items()) if name in self.left and allowance["owner"] == owner}
        self.result = {"other": mine, "balances": str(self.free.get(owner, 0))}

    def _settle(self, allowance, at):
        handed = self.handed.get(allowance["digest"], [])
        settled = settle_allowance(_n(allowance["ceiling"]["amount"]), allowance.get("overflow", "share"), allowance["present_by"], handed, self.pauses)
        for p in handed:
            paid = _n(settled["paid"][p["digest"]])
            if "charged" not in p:
                self.free[p["payee"]] = self.free.get(p["payee"], 0) + paid
            if p["lowered"] is not None:  # TRD-019: from now on only what was paid counts
                debt, since, _ = self.lowered[p["lowered"]]
                self.lowered[p["lowered"]] = debt, since, paid
                self.debts[debt][0][2] = max(0, self._open_at(debt, at))
            self.offline[p["digest"]] = "settled"
        self.free[allowance["owner"]] += _n(settled["returned"])
        del self.left[allowance["digest"]]

    def view(self):
        text = lambda numbers: {k: str(v) for k, v in sorted(numbers.items())}
        return {"result": self.result, "free": text(self.free), "receipts": {d: text(r) for d, r in sorted(self.receipts.items())},
                "open": {d: [[*row[:2], str(row[2])] for row in rows] for d, rows in sorted(self.debts.items())}, "allowances": text(self.left),
                "purchases": text({d: a["price"]["amount"] for d, a in self.purchases.items()}), "charged": text(self.charged), "presented": sorted(d for d, result in self.offline.items() if result == "presented"),
                **({"outgoing": {p["digest"]: p["amount"]["amount"] for p in self.outgoing.values()}} if self.outgoing else {}), **({"owes": text(self.owes)} if any(self.owes.values()) else {})}


def check_key_total(delegation, done, new):
    """WIR-022 for the software of the caller, which sees every record keeper. done holds what it signed before: allowances with their ceiling and operations with their price.
    keys are the delegations of all working keys that signed each of them, and allowance_keys those of the keys that signed the allowance that pays an operation. Return the total with the new one."""
    entry = lambda x: delegated_limit(delegation, {"price": x["amount"], "record_keeper": x["record_keeper"]})
    applies, name = entry(new), delegation["delegation_id"]
    counts = lambda x: 0 if name not in x["keys"] or name in x["allowance_keys"] or entry(x) != applies else _n(x["amount"]["amount"])
    total = sum(counts(x) for x in [*done, new])
    if applies is None or _n(new["amount"]["amount"]) > _n(applies["max_per_operation"]) or total > _n(applies["max_total"]):
        raise Refused("NOT_AUTHORIZED", "total of the working key")
    return total


# 3 Set-off
def open_part(obligation, changes, reductions, payments=()):
    """TRD-019 and TRD-036: what is still open of a debt. reductions come from committed decisions. payments were booked under TRD-042, or are offline payments
    that name this debt. paid is what one of those received in the settlement, or null before it."""
    left, previous = int(obligation["amount"]), None
    offline = [dict(p, amount=p["amount"] if p["paid"] is None else p["paid"]) for p in payments if "offline_payment" in p and (p["owner"], p["payee"]) == (obligation["debtor"], obligation["creditor"])]
    entries = [("change", c) for c in changes] + [("other", r) for r in [*reductions, *(p for p in payments if "payment" in p), *offline]]
    for kind, item in sorted(entries, key=lambda e: e[1]["recorded_at"]):
        if kind == "change":
            if item["issuer"] != obligation["creditor"]:
                raise Refused("NOT_AUTHORIZED", "only the creditor signs")
            if item["previous"] != previous or int(item["sequence"]) != 1 + sum(1 for c in changes if c["recorded_at"] < item["recorded_at"]):
                raise Refused("BINDING_MISMATCH", "sequence")
            if item["kind"] == "expired" and not obligation["can_expire"]:
                raise Refused("BINDING_MISMATCH", "the agreement states no expiry")
            previous = item["digest"]
        left -= int(item["amount"])
        if left < 0 or kind == "change" and int(item["open"]) != left:
            raise Refused("BINDING_MISMATCH", "open part")
    return str(left)


def passed_on(old, new, released):
    """TRD-019: whom the debtor pays after the old creditor passed a claim on. released is the amount that the old creditor signed as released."""
    if new["debtor"] != old["debtor"] or new["source"] != old["digest"]:
        raise Refused("BINDING_MISMATCH", "not made for this debt")
    if _n(released) != _n(new["amount"]):
        return {old["creditor"]: old["open"]}
    rest = _n(old["open"]) - _n(released)
    return {**({old["creditor"]: str(rest)} if rest else {}), new["creditor"]: new["amount"]}


def check_clearing(entries, positions, obligations=()):
    """TRD-021. obligations are the records that the verifier holds."""
    names = [e["obligation_digest"] for e in entries]
    if names != sorted(set(names)):
        raise Refused("MALFORMED", "entry order")
    if any(sum(is_digest_of(name, record) for name in names) > 1 for record in obligations):
        raise Refused("BINDING_MISMATCH", "one debt under two digests")
    net = {}
    for e in entries:
        if not _n(e["reduce"]):
            raise Refused("MALFORMED", "nothing is reduced")
        if _n(e["reduce"]) > _n(e["open"]) or e["debtor"] == e["creditor"]:
            raise Refused("BINDING_MISMATCH", "reduction")
        asset = (e["asset_id"], e["exponent"])
        for party, sign in ((e["debtor"], 1), (e["creditor"], -1)):
            changes = net.setdefault(party, {})
            changes[asset] = changes.get(asset, 0) + sign * _n(e["reduce"])
    wanted = {party: [{"asset_id": a, "exponent": x, "delta": str(d)} for (a, x), d in sorted(changes.items()) if d]
              for party, changes in net.items()}
    if len(positions) != len(wanted) or {p["party"]: p["changes"] for p in positions} != wanted:
        raise Refused("BINDING_MISMATCH", "positions")


class Reservation:
    """TRD-022, 023 and 037 for one party that has signed its consent."""

    def __init__(self):
        self.state, self.answers, self.refused, self.agreed = "reserved", {}, set(), set()
        self.decisions, self.unsure = set(), False

    def _apply(self):
        """The agreement of all parties to one number, or a decider that signed both results, ends the batch also after it was applied."""
        open_release = any(a == "agree" and n not in self.refused for n, a in self.answers.items())
        if any(self.answers.get(n) == "agree" for n in self.agreed) or self.state == "reduced" and "abandoned" in self.decisions:
            self.state = "free"
        elif self.state == "reserved" and self.decisions and not open_release and not self.unsure:
            self.state = "free" if "abandoned" in self.decisions else "reduced"

    def decided(self, result):
        self.decisions.add(result)
        self._apply()

    def release(self, number, willing=True):
        """Answer one numbered release, once and for all."""
        if number not in self.answers:
            if self.unsure:
                return
            self.answers[number] = "agree" if willing and self.state != "reduced" else "refuse"
        if self.answers[number] == "refuse":
            self.refused.add(number)
        self._apply()

    def others(self, number, answer):
        """agree: every other party agreed to this number. refuse: at least one refused."""
        (self.agreed if answer == "agree" else self.refused).add(number)
        self._apply()

    def restored(self, answers):
        """The store came back from an old backup with these answers, and later ones can be lost."""
        self.__init__()
        self.answers, self.unsure = dict(answers), True

    def reminded(self, answers):
        """Every other party has sent the answers of this party that it holds."""
        self.answers.update(answers)
        self.refused |= {n for n, a in self.answers.items() if a == "refuse"}
        self.unsure = False
        self._apply()

    def view(self):
        return {"state": self.state, "answers": dict(sorted(self.answers.items()))}


# 4 Offline payments
def check_offline_payment(allowance, payment, before, spent="0"):
    """TRD-025. before is the payment before this one, and spent the sum of all payments before it, as far as the reader has them."""
    if not _n(payment["amount"]["amount"]):
        raise Refused("MALFORMED", "nothing is paid")
    if payment["signed_by"] != allowance["holder"]:
        raise Refused("SIGNATURE_INVALID", "not the holder")
    if any(payment["amount"][m] != allowance["ceiling"][m] for m in ("asset_id", "exponent")):
        raise Refused("ASSET_MISMATCH")
    first = payment["sequence"] == "1"
    linked = before is None or payment["previous"] == before["digest"] and _n(payment["sequence"]) == _n(before["sequence"]) + 1
    if (payment["allowance_digest"] != allowance["digest"] or payment["payee"] != (allowance["payee"] or payment["payee"])
            or _n(payment["amount"]["amount"]) > _n(allowance["ceiling"]["amount"]) - _n(spent) or first != (payment["previous"] is None) or not linked):
        raise Refused("BINDING_MISMATCH", "payment")
    if not instant(allowance["not_before"]) <= instant(payment["issued_at"]) < instant(allowance["expires_at"]):
        raise Refused("NOT_CURRENT", "period of the allowance")


def settle_allowance(ceiling, overflow, present_by, payments, pauses=()):
    """TRD-026. payments holds {"digest", "sequence", "amount", "presented_at"} of payments that TRD-025 allows, and in "charged" what was charged when one paid for an acceptance."""
    unique = {p["digest"]: p for p in sorted(payments, key=lambda p: p["presented_at"], reverse=True)}
    last, _ = moved(instant(present_by), [(instant(a), instant(b)) for a, b in pauses])
    valid, everything, paid = [p for p in unique.values() if instant(p["presented_at"]) < last], ceiling, dict.fromkeys(unique, 0)
    in_time = sum(_n(p["amount"]) for p in valid)
    for p in [p for p in valid if "charged" in p]:  # it keeps what was charged, and the others share the rest
        paid[p["digest"]] = _n(p["charged"])
        ceiling -= paid[p["digest"]]
        valid.remove(p)
    total = sum(_n(p["amount"]) for p in valid)
    if total <= ceiling:
        paid.update({p["digest"]: _n(p["amount"]) for p in valid})
    elif overflow == "first":
        left = ceiling
        for p in sorted(valid, key=lambda p: (_n(p["sequence"]), p["digest"])):
            paid[p["digest"]] = min(left, _n(p["amount"]))
            left -= paid[p["digest"]]
    else:
        paid.update({p["digest"]: _n(p["amount"]) * ceiling // total for p in valid})
        rest = sorted(valid, key=lambda p: (-(_n(p["amount"]) * ceiling % total), p["digest"]))
        for p in rest[:ceiling - sum(paid[p["digest"]] for p in valid)]:
            paid[p["digest"]] += 1
    return {"present_by": _text(last), "total": str(in_time), "paid": {d: str(a) for d, a in sorted(paid.items())}, "returned": str(everything - sum(paid.values()))}


def double_use(ceiling, payments):
    """TRD-027: the payments that together prove that the holder used the allowance twice."""
    unique = {p["digest"]: p for p in payments}
    if sum(_n(p["amount"]) for p in unique.values()) > ceiling:
        return sorted(unique)
    same = lambda a, b: a["digest"] != b["digest"] and (a["sequence"] == b["sequence"] or a["previous"] == b["previous"])
    return sorted(d for d, p in unique.items() if any(same(p, other) for other in unique.values()))


# 5 Reputation
def after_notices(record, notices, others):
    """TRD-028: the record that a reader uses after these notices, and those that it shows. others maps the digests of replacements to records."""
    past = record["type"] == "wwap.observation" or instant(record["period_end"]) <= instant(record["issued_at"])
    use, show, disputed = record["digest"], {record["digest"]}, False
    about = [m for m in ("type", "issuer", "subject", "acceptance_digest", "order_digest", "period_start", "period_end") if m in record]
    for n in notices:
        if n["kind"] == "disputed" or n["kind"] == "withdrawn" and n["issuer"] == record["issuer"] and past:
            disputed = True
        elif n["issuer"] != record["issuer"] and n["kind"] in ("withdrawn", "corrected"):
            raise Refused("NOT_AUTHORIZED", "only the issuer")
        elif n["kind"] == "withdrawn":
            use = None
        elif n["kind"] == "corrected":
            new = others.get(n["replacement"], {})
            if any(new.get(m) != record[m] for m in about):
                raise Refused("BINDING_MISMATCH", "replacement")
            use, show = new["digest"], show | {new["digest"]}
    return {"use": use, "show": sorted(show), "disputed": disputed}


def independent(observations):
    """TRD-029: the largest number of observations of which no two share a job or an owner."""
    jobs, taken = {}, {}
    for o in observations:
        jobs.setdefault(o["owner"], []).append(o["job"])

    def place(owner, tried):
        """Give this owner a job, and move other owners to another job of theirs when that is needed."""
        for job in jobs[owner]:
            if job not in tried:
                tried.add(job)
                if job not in taken or place(taken[job], tried):
                    taken[job] = owner
                    return True
        return False
    return sum(place(owner, set()) for owner in jobs)


def check_licence(record, issuers, criterion, withdrawn, at, known_at, recent_seconds):
    """TRD-039: what a reader reports about a permission. known_at says from when its identity records and notices are."""
    claim = record["claims"][0]
    if record["issuer"] not in issuers:
        raise Refused("NOT_AUTHORIZED", "issuer")
    if (record["criterion"] != criterion or record["population"] != criterion or record["expires_at"] != record["period_end"] or len(record["claims"]) != 1
            or (claim["unit"], claim["exponent"], claim["count"], claim["out_of"], record["unresolved"]) != ("person", None, "1", None, "0")):
        raise Refused("BINDING_MISMATCH", "not this permission")
    _current(record["period_start"], record["period_end"], at)
    if withdrawn:
        raise Refused("NOT_CURRENT", "the issuer ended it")
    recent = instant(at) - instant(known_at) <= datetime.timedelta(seconds=recent_seconds)
    return {"report": "current"} if recent else {"report": "as-of", "time": known_at}


def check_presentation(presentation, records, reader, nonce, at):
    """TRD-039. records maps each digest to the record that came with it."""
    if presentation["audience"] != reader or presentation["nonce"] != nonce:
        raise Refused("BINDING_MISMATCH", "made for somebody else")
    if sorted(records) != presentation["records"] or any(r["subject"] != presentation["issuer"] for r in records.values()):
        raise Refused("BINDING_MISMATCH", "records of somebody else")
    _current(presentation["issued_at"], presentation["expires_at"], at)


# 6 Funding rounds
def counted(amount, count_asset, rates):
    """TRD-031: the value of a pledge in the count asset, or None when its asset does not count."""
    if (amount["asset_id"], amount["exponent"]) == (count_asset["asset_id"], count_asset["exponent"]):
        return _n(amount["amount"])
    for r in rates:
        if (amount["asset_id"], amount["exponent"]) == (r["asset_id"], r["exponent"]):
            return _n(amount["amount"]) * _n(r["numerator"]) // _n(r["denominator"])
    return None


def funding_result(minimum, closes_at, keepers, pledges, count_asset, rates):
    """TRD-032. The decider computes the counted amount itself and counts each hold once."""
    held = {}
    for p in sorted(pledges, key=lambda p: p["digest"]):
        good = p["record_keeper"] in keepers and p["held_at"] and instant(p["held_at"]) < instant(closes_at)
        if good and counted(p["amount"], count_asset, rates) == _n(p["counted"]):
            held.setdefault(p["hold_digest"], p)
    counted_ = list(held.values())
    total = sum(_n(p["counted"]) for p in counted_)
    return {"result": "met" if total >= minimum else "not-met", "counted_total": str(total), "pledges": sorted(p["digest"] for p in counted_)}


class PledgeHold(Reserve):
    """TRD-031 and TRD-032: the hold of one pledge at a listed record keeper."""

    def __init__(self, terms, pledge, amount):
        super().__init__(_n(amount), terms["give_up_at"])
        self.terms, self.pledge, self.hour = terms, pledge, None

    def tick(self, at):
        if instant(at) >= instant(self.until):
            self.end(False)

    def pause(self, begins, at):
        self.tick(_text(_noted(begins)))
        until, self.hour = moved(instant(self.until), [(instant(begins), instant(at))], self.hour)
        self.until = _text(until)
        self.tick(_text(_noted(at)))

    def funded(self, issuer, result, pledges, recorded_at, at):
        self.tick(at)
        if issuer != self.terms["decider"]:
            raise Refused("NOT_AUTHORIZED", "decider")
        if instant(recorded_at) >= instant(self.terms["decide_by"]):
            raise Refused("BINDING_MISMATCH", "decided too late")
        self.end(result == "met" and self.pledge in pledges)


# 7 Help for a person who cannot sign
def follow_up(action, notices):
    """TRD-034: until when someone else has to follow up, or null when the second observer has confirmed the record."""
    seen = any(n["kind"] == "confirmed" and n["issuer"] == action["second_observer"] and n["subject"] == action["digest"] for n in notices)
    return None if seen else action["follow_up_by"]


def check_assisted_order(order):
    """TRD-048: an order that is placed for somebody who acts without a device."""
    if order["arbiter"] is None or order["object_within_seconds"] < TWO_DAYS or any(s["if_silent"] != "return" for s in order["slices"]):
        raise Refused("BINDING_MISMATCH", "nobody could object in time")


def name(text):
    """A stand-in digest for the vectors of this document."""
    return "shake256-512:" + hashlib.shake_256(b"WWAP trade vector " + text.encode()).hexdigest(64)
