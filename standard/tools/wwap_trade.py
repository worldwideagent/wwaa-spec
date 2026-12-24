"""The money and state rules of WWAP Trade as short, readable Python. The text in trade.md decides."""

import datetime
import hashlib

from wwap_core import SKEW, Refused, delegated_limit, fits, instant

LONGEST_GAP = datetime.timedelta(seconds=300)
MORE_TIME = datetime.timedelta(seconds=3600)
TWO_DAYS = 172800


def _n(text):
    return int(text)


def _current(start, end, at):
    """WIR-009 for a receiver: the start can lie a little in its future."""
    if instant(start) - instant(at) > SKEW or instant(at) >= instant(end):
        raise Refused("NOT_CURRENT", "period")


def _text(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def moved(date, pauses):
    """WIR-057: a date that had not passed when a pause began moves by the length of the pause and one hour more."""
    for since, until in pauses:
        if until - since > LONGEST_GAP and date > since:
            date += until - since + MORE_TIME
    return date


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
    return all(_slice_fits(s) for s in r["slices"]) and not (alone and (
        len(r["slices"]) != 1 or r["state"] not in ("confirmed", "finished") or r["slices"][0]["state"] not in ("waiting", "final")))


def _round_fits(r):
    """TRD-031: the count asset has no rate, and the three instants follow each other."""
    dates = [instant(r[m]) for m in ("closes_at", "decide_by", "give_up_at")]
    return r["count_asset"]["asset_id"] not in [x["asset_id"] for x in r["rates"]] and dates == sorted(set(dates))


MEMBERS = {
    "wwap.work-terms": lambda r: (r["share_ppm"] == 0) == (r["payees"] == []),
    "wwap.hold": _hold_fits,
    "wwap.settlement": lambda r: (r["to_payee"] is None) == (r["to_caller"] is None) != (r["deadline"] is None),
    "wwap.offline-payment": lambda r: (r["sequence"] == "1") == (r["previous"] is None),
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
    if record["type"] == "wwap.offline-payment" and len(record["signatures"]) != 1:
        raise Refused("MALFORMED", "one signature")
    if not MEMBERS.get(record["type"], lambda r: True)(record):
        raise Refused("BINDING_MISMATCH", "members do not fit each other")


# 1 Published work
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
    return sorted(n["digest"] for n in notices if n["subject"] in [work["digest"], *work["sources"]])


def source_share(total_sales, share_ppm, already_paid):
    """TRD-005: what is due now, on the running total."""
    return total_sales * share_ppm // 1000000 - already_paid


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


def check_order(order, consents, payees=None, terms=(), at=None):
    """TRD-006 to TRD-008. consents maps a person to the two lists it signed. payees are those of the quote. terms are the work-terms that came in place of consents."""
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
    if order["arbiter"] in {order["caller"]} | {s["payee"] for s in slices}:
        raise Refused("BINDING_MISMATCH", "the arbiter would decide about its own money")
    agreed = _agreed_by_terms(order, terms, at)
    for s in slices:
        if instant(s["deadline"]) <= instant(order["confirm_by"]):
            raise Refused("BINDING_MISMATCH", "deadline")
        sums[s["payee"], s["role"]] = sums.get((s["payee"], s["role"]), 0) + _n(s["amount"])
    for who in sorted(people(order) - {order["issuer"], order["caller"]}):
        if who in consents:
            if consents[who] != duties(order, who):
                raise Refused("BINDING_MISMATCH", "consent to something else")
        elif who not in agreed:
            raise Refused("NOT_AUTHORIZED", "someone did not agree")
    if payees is not None:
        shown = {}
        for p in payees:
            shown[p["identity"], p["role"]] = shown.get((p["identity"], p["role"]), 0) + _n(p["amount"])
        if shown != sums:
            raise Refused("BINDING_MISMATCH", "payees of the quote")


def longest_hold(order):
    """TRD-009: the latest instant at which money can still be held, as long as the record keeper has no pause."""
    periods = len(order["slices"]) * order["decide_within_seconds"] if order["arbiter"] else 0
    last = max(instant(s["deadline"]) for s in order["slices"])
    return _text(last + datetime.timedelta(seconds=order["object_within_seconds"] + periods))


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
        self.slices = {s["slice_id"]: {"terms": s, "held": _n(s["amount"]), "released": 0, "returned": 0, "final": False,
                                       "deadline": instant(s["deadline"]), "result": None, "ready": None, "stopped": None, "met": None, "by": None}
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
        if issuer not in people(self.order):
            raise Refused("OPERATION_NOT_FOUND", "not named in the order")

    # What time and the rules of TRD-014 do on their own
    def tick(self, at):
        now = instant(at)
        if self.state == "reserved" and now >= instant(self.order["confirm_by"]):
            self._return_all("lapsed")
        while self.state == "confirmed" and self.disputes and min(d["until"] for d in self.disputes.values()) <= now:
            dispute = min(self.disputes.values(), key=lambda d: (d["until"], d["id"]))
            self._apply(dispute["until"])
            to_payee = self.order["if_undecided"] == "payee"
            self._end(dispute, {n: (self.slices[n]["held"] if to_payee else 0, to_payee) for n in dispute["slices"]}, dispute["until"], "undecided")
        self._apply(now)

    def pause(self, begins, at):
        """WIR-057. A slice that is stopped has no running date of its own. Only the time of the arbiter moves then."""
        self.tick(begins)
        gap = [(instant(begins), instant(at))]
        for s in self.slices.values():
            if not s["final"] and not s["stopped"]:
                s["deadline"] = moved(s["deadline"], gap)
                s["ready"] = s["ready"] and moved(s["ready"], gap)
        for d in self.disputes.values():
            d.update(until=moved(d["until"], gap), half=moved(d["half"], gap))
        self.tick(at)

    def _apply(self, now):
        if self.state != "confirmed":
            return
        free = [s for s in self.slices.values() if not s["final"] and not s["stopped"]]
        for s in free:
            if not s["result"] and now >= s["deadline"]:
                s.update(result="met" if s["terms"]["if_silent"] == "release" else "not-met", ready=s["deadline"], by="silence")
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

    def _open_slice(self, name):
        if self.state != "confirmed" or self.slices[name]["final"]:
            raise Refused("NOT_CURRENT", "the slice is final")
        return self.slices[name]

    # TRD-014
    def event(self, slice_id, issuer, result, at, delegation=None):
        self.tick(at)
        s = self.slices.get(slice_id)
        if s is None or s["terms"]["event_by"] != issuer:
            raise Refused("NOT_AUTHORIZED", "event")
        if self.state not in ("confirmed", "finished"):
            raise Refused("NOT_CURRENT", "the hold is not confirmed")
        if issuer == self.order["caller"] and result == "met":
            allowed(delegation, ("serve", "spend"), dict(self.order["price"], amount=s["terms"]["amount"]), self.order["record_keeper"])
        self._state(s, result, at, "event")

    def _state(self, s, result, at, by):
        if not s["final"] and not s["result"]:
            s.update(result=result, by=by, ready=instant(at) + datetime.timedelta(seconds=self.order["object_within_seconds"]), seen=instant(at))
            self._apply(instant(at))

    # TRD-015, TRD-016 and TRD-044
    def _below(self, names):
        """The named slices and all that depend on them."""
        names = set(names)
        while True:
            more = {n for n, s in self.slices.items() if n not in names and names & set(s["terms"]["depends_on"])}
            if not more:
                return names
            names |= more

    def dispute(self, dispute_id, issuer, slice_ids, at):
        self.tick(at)
        if self.order["arbiter"] is None or issuer not in {self.order["caller"]} | {s["terms"]["payee"] for s in self.slices.values()}:
            raise Refused("NOT_AUTHORIZED", "dispute")
        if self.state != "confirmed":
            raise Refused("NOT_CURRENT", "the hold is not confirmed")
        named = {n for d in self.disputes.values() for n in d["slices"]}
        if dispute_id in self.disputes or any(self._open_slice(n) and n in named for n in slice_ids):
            raise Refused("NOT_CURRENT", "already in dispute")
        whole = datetime.timedelta(seconds=self.order["decide_within_seconds"])
        stopped = {n for n in self._below(slice_ids) if not self.slices[n]["final"]}
        heard = {self.order["caller"], self.order["issuer"]} | {self.slices[n]["terms"]["payee"] for n in stopped}
        self.disputes[dispute_id] = {"id": dispute_id, "slices": list(slice_ids), "until": instant(at) + whole, "half": instant(at) + whole / 2,
                                     "heard": heard - {issuer}, "silent": heard - {issuer}}
        for name in stopped:
            self.slices[name]["stopped"] = self.slices[name]["stopped"] or instant(at)

    def answer(self, dispute_id, issuer, digest, at):
        self.tick(at)
        first = self.answers.get((dispute_id, issuer))
        if first == digest:
            return
        if first or dispute_id not in self.disputes:
            raise Refused("NOT_CURRENT", "answered before, or the dispute has ended")
        if issuer not in self.disputes[dispute_id]["heard"]:
            raise Refused("NOT_AUTHORIZED", "answer")
        self.answers[dispute_id, issuer] = digest
        self.disputes[dispute_id]["silent"].discard(issuer)

    def _end(self, dispute, results, now, by):
        for name, (to_payee, met) in results.items():
            self._finish(self.slices[name], to_payee, met, by)
        dispute["slices"] = [n for n in dispute["slices"] if not self.slices[n]["final"]]
        self.disputes = {i: d for i, d in self.disputes.items() if d["slices"]}
        still = self._below(n for d in self.disputes.values() for n in d["slices"])
        for name, s in self.slices.items():
            if s["stopped"] and name not in still:
                s["deadline"] += now - s["stopped"]
                if s["result"] and s["ready"] > s["stopped"]:
                    s["ready"] += now - max(s["stopped"], s.get("seen", s["stopped"]))
                s["stopped"] = None
        self._apply(now)

    def check_owed(self, owed):
        """TRD-017: a payee owes back at most what was released to it before this decision. owed covers all decisions."""
        for name in {o["from"] for o in owed}:
            paid = sum(s["released"] for s in self.slices.values() if s["terms"]["payee"] == name)
            if sum(_n(o["amount"]) for o in owed if o["from"] == name) > paid:
                raise Refused("BINDING_MISMATCH", "owed")
        if any(o["to"] != self.order["caller"] for o in owed):
            raise Refused("BINDING_MISMATCH", "owed")

    def decide(self, dispute_id, issuer, awards, at, owed=()):
        self.tick(at)
        if issuer != self.order["arbiter"]:
            raise Refused("NOT_AUTHORIZED", "arbiter")
        if dispute_id not in self.disputes:
            raise Refused("NOT_CURRENT", "dispute")
        dispute = self.disputes[dispute_id]
        if dispute["silent"] and instant(at) < dispute["half"]:
            raise Refused("NOT_CURRENT", "not everyone was heard")
        if sorted(a["slice_id"] for a in awards) != sorted(dispute["slices"]) or any(
                _n(a["to_payee"]) + _n(a["to_caller"]) != self.slices[a["slice_id"]]["held"] for a in awards):
            raise Refused("BINDING_MISMATCH", "award")
        self.check_owed(self.owed + list(owed))
        self.owed += owed
        self._end(dispute, {a["slice_id"]: (_n(a["to_payee"]), a["met"]) for a in awards}, instant(at), "decision")

    # TRD-038
    def settle(self, signers, slice_id, to_payee, to_caller, deadline, at, delegations=None):
        """delegations maps a signer to the delegation of its working key. Everyone else signed with identity keys."""
        self.tick(at)
        s, caller, now = self._open_slice(slice_id), self.order["caller"], instant(at)
        payee, signers = s["terms"]["payee"], set(signers)
        dispute = next((d for d in self.disputes.values() if slice_id in d["slices"]), None)
        for who, key in (delegations or {}).items():
            allowed(key, ("spend",), dict(self.order["price"], amount=(to_payee if who == caller else to_caller) or "0"), self.order["record_keeper"])
        if deadline is not None:
            below = [self.slices[n] for n in self._below([slice_id])]
            if not {caller} | {b["terms"]["payee"] for b in below} <= signers:
                raise Refused("NOT_AUTHORIZED", "someone else depends on the deadline")
            if s["stopped"] or s["result"] or instant(deadline) <= s["deadline"]:
                raise Refused("NOT_CURRENT", "deadline")
            later = instant(deadline) - s["deadline"]
            for b in below:
                if not (b["final"] or b["stopped"] or b["result"]):
                    b["deadline"] += later
            return
        if _n(to_payee) + _n(to_caller) != s["held"]:
            raise Refused("BINDING_MISMATCH", "settlement")
        both, whole_back = {caller, payee} <= signers, _n(to_payee) == 0
        if not both and not (caller in signers and _n(to_caller) == 0) and not (payee in signers and whole_back and not dispute):
            raise Refused("NOT_AUTHORIZED", "settlement")
        if both or caller in signers or s["result"] == "met":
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


# 5 First jobs
def check_trial(trial, order, signed_by):
    """TRD-030: the trial and the work order that it names. signed_by lists the identities that signed the trial."""
    if set(signed_by) != {trial["underwriter"], trial["worker"]}:
        raise Refused("SIGNATURE_INVALID", "underwriter and worker")
    pay = {s["event"]: s for s in order["slices"] if s["payee"] == trial["worker"]}
    sure, covered, owes = (_n(trial[m]["amount"]) for m in ("worker_pay_on_fail", "max_loss", "worker_owes_on_fail"))
    persons = [trial[who] for who in ("worker", "caller", "underwriter", "evaluator")]
    if (trial["evaluator"] in persons[:3] or order["arbiter"] in [None, *persons] or order["if_undecided"] != "payee" or order["object_within_seconds"] < TWO_DAYS
            or order["caller"] != trial["caller"] or any(s["depends_on"] for s in pay.values())
            or sum(s["payee"] == trial["worker"] for s in order["slices"]) != 2 or {e: s["if_silent"] for e, s in pay.items()} != {"delivered": "release", "approved": "return"}
            or any(s["event_by"] != trial["evaluator"] for s in pay.values()) or _n(pay["delivered"]["amount"]) != sure or sure > covered or owes > sure):
        raise Refused("BINDING_MISMATCH", "trial")


def check_cover(hold, trial_digest, trial, order):
    """TRD-030: what the caller checks before it accepts the work order."""
    wanted = {"issuer": order["record_keeper"], "subject": trial_digest, "acceptance_digest": None, "state": "confirmed"}
    if any(hold[m] != value for m, value in wanted.items()) or [s["held"] for s in hold["slices"]] != [trial["max_loss"]["amount"]]:
        raise Refused("BINDING_MISMATCH", "cover")


class Trial(Hold):
    """TRD-030: the hold of the work order, and beside it the hold of the cover at the same record keeper."""

    def __init__(self, trial, order, signed_by):
        check_trial(trial, order, signed_by)
        super().__init__(order)
        self.placed, self.cover = False, Reserve(_n(trial["max_loss"]["amount"]), order["confirm_by"])
        self.second = next(s["slice_id"] for s in order["slices"] if s["payee"] == trial["worker"] and s["event"] == "approved")

    def reserve(self, at):
        self.tick(at)
        self.placed = True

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


class Accounts:
    """TRD-024 and TRD-042: the free money in one asset, and what its owners ordered."""

    def __init__(self, record_keeper, asset, free, receipts, obligations, decisions):
        self.keeper, self.asset, self.free = record_keeper, asset, {who: _n(a) for who, a in free.items()}
        self.receipts = {d: {n: _n(r[n]) for n in ("revision", "returned")} for d, r in receipts.items()}
        self.debts = {d: [[r["provider"], r["caller"], _n(r["charged"]) - _n(r["returned"])]] for d, r in receipts.items()}
        self.debts.update({d: [[o["debtor"], o["creditor"], _n(o["open"])]] for d, o in obligations.items()})
        self.debts.update({d: [[o["from"], o["to"], _n(o["amount"])] for o in x["owed"]] for d, x in decisions.items()})
        self.payments, self.allowances, self.purchases, self.offline, self.used, self.result = {}, {}, {}, {}, {}, None

    def _take(self, who, money, delegation):
        """Money leaves the free part of an account, within the limits of a working key."""
        amount, name = _n(money["amount"]), delegation and delegation["delegation_id"]
        if (money["asset_id"], money["exponent"]) != (self.asset["asset_id"], self.asset["exponent"]):
            raise Refused("ASSET_MISMATCH")
        allowed(delegation, ("spend",), money, self.keeper)
        total = self.used.get(name, 0) + amount
        if delegation and amount and total > _n(delegated_limit(delegation, {"price": money, "record_keeper": self.keeper})["max_total"]):
            raise Refused("NOT_AUTHORIZED", "total of the working key")
        if amount > self.free.get(who, 0):
            raise Refused("FUNDS_NOT_AVAILABLE")
        self.used[name] = total
        self.free[who] -= amount

    def _debt(self, payment):
        """TRD-042: the open claim that a payment names. The payment has to have the same two persons."""
        rows = [row for row in self.debts.get(payment["for"], ()) if row[0] == payment["issuer"]]
        if payment["for"] in self.debts and not rows:
            raise Refused("NOT_AUTHORIZED", "someone else owes this")
        row = next((row for row in rows if row[1] == payment["payee"]), None)
        if row is None or _n(payment["amount"]["amount"]) > row[2]:
            raise Refused("BINDING_MISMATCH", "payee or amount")
        return row

    def pay(self, payment, at, delegation=None):
        name = payment["issuer"], payment["payment_id"]
        if payment["record_keeper"] != self.keeper:
            raise Refused("BINDING_MISMATCH", "another record keeper")
        if name in self.payments and self.payments[name][0] != payment["digest"]:
            raise Refused("OPERATION_KEY_CONFLICT")
        if name not in self.payments:
            result = "refused" if instant(at) >= instant(payment["expires_at"]) else "booked"
            if result == "booked":
                self._book(payment, delegation)
            self.payments[name] = payment["digest"], result
        self.result = self.payments[name][1]

    def _book(self, payment, delegation):
        amount, debt = _n(payment["amount"]["amount"]), None if payment["for"] is None else self._debt(payment)
        self._take(payment["issuer"], payment["amount"], delegation)
        self.free[payment["payee"]] = self.free.get(payment["payee"], 0) + amount
        if debt:
            debt[2] -= amount
        if payment["for"] in self.receipts:
            receipt = self.receipts[payment["for"]]
            receipt.update(revision=receipt["revision"] + 1, returned=receipt["returned"] + amount)

    def allow(self, allowance, signed_by, at):
        """The owner has signed. The record keeper sets the ceiling aside and signs too."""
        if allowance["digest"] not in self.allowances:
            check_allowance(allowance, signed_by, ("owner",))
            self._take(allowance["owner"], allowance["ceiling"], signed_by[allowance["owner"]])
            self.allowances[allowance["digest"]] = allowance
        self.result = "signed"

    def _replaces(self, payment, acceptance):
        """TRD-026: whether this offline payment takes the place of the charge for this acceptance or order."""
        owner = self.allowances[payment["allowance_digest"]]["owner"]
        return (payment["pays"], payment["payee"], owner) == (acceptance["digest"], acceptance["provider"], acceptance["caller"])

    def reserve(self, acceptance, at):
        """The price of an acceptance or an order is set aside."""
        if any(self._replaces(p, acceptance) for p in self.offline.values()):
            raise Refused("BINDING_MISMATCH", "paid offline")
        if acceptance["digest"] not in self.purchases:
            self._take(acceptance["caller"], acceptance["price"], None)
            self.purchases[acceptance["digest"]] = acceptance
        self.result = "set-aside"

    def present(self, payment, at):
        """TRD-026: an offline payment that keeps the rules of TRD-025 arrives in time."""
        if payment["allowance_digest"] not in self.allowances or any(self._replaces(payment, a) for a in self.purchases.values()):
            raise Refused("BINDING_MISMATCH", "unknown allowance, or charged already")
        self.offline[payment["digest"]] = payment
        self.result = "presented"

    def view(self):
        text = lambda numbers: {k: str(v) for k, v in sorted(numbers.items())}
        return {"result": self.result, "free": text(self.free), "receipts": {d: text(r) for d, r in sorted(self.receipts.items())},
                "open": {d: [[*row[:2], str(row[2])] for row in rows] for d, rows in sorted(self.debts.items())}, "allowances": text({d: a["ceiling"]["amount"] for d, a in self.allowances.items()}),
                "purchases": text({d: a["price"]["amount"] for d, a in self.purchases.items()}), "presented": sorted(self.offline)}


# 3 Set-off
def open_part(obligation, changes, reductions, payments=()):
    """TRD-019 and TRD-036: what is still open of a debt. reductions come from committed decisions, payments were booked under TRD-042 or paid under TRD-026."""
    left, previous = int(obligation["amount"]), None
    entries = [("change", c) for c in changes] + [("other", r) for r in [*reductions, *payments]]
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


def check_clearing(entries, positions):
    """TRD-021."""
    names = [e["obligation_digest"] for e in entries]
    if names != sorted(set(names)):
        raise Refused("MALFORMED", "entry order")
    net = {}
    for e in entries:
        if not 0 < _n(e["reduce"]) <= _n(e["open"]) or e["debtor"] == e["creditor"]:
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
    if payment["signed_by"] != allowance["holder"]:
        raise Refused("SIGNATURE_INVALID", "not the holder")
    if any(payment["amount"][m] != allowance["ceiling"][m] for m in ("asset_id", "exponent")):
        raise Refused("ASSET_MISMATCH")
    first = payment["sequence"] == "1"
    linked = before is None or payment["previous"] == before["digest"] and _n(payment["sequence"]) == _n(before["sequence"]) + 1
    if (payment["allowance_digest"] != allowance["digest"] or payment["payee"] != (allowance["payee"] or payment["payee"])
            or not 0 < _n(payment["amount"]["amount"]) <= _n(allowance["ceiling"]["amount"]) - _n(spent) or first != (payment["previous"] is None) or not linked):
        raise Refused("BINDING_MISMATCH", "payment")
    if not instant(allowance["not_before"]) <= instant(payment["issued_at"]) < instant(allowance["expires_at"]):
        raise Refused("NOT_CURRENT", "period of the allowance")


def settle_allowance(ceiling, overflow, present_by, payments, pauses=()):
    """TRD-026. payments holds {"digest", "sequence", "amount", "presented_at"} of payments that TRD-025 allows."""
    unique = {p["digest"]: p for p in sorted(payments, key=lambda p: p["presented_at"], reverse=True)}
    last = moved(instant(present_by), [(instant(a), instant(b)) for a, b in pauses])
    valid = [p for p in unique.values() if instant(p["presented_at"]) < last]
    total, paid = sum(_n(p["amount"]) for p in valid), dict.fromkeys(unique, 0)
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
        for p in rest[:ceiling - sum(paid.values())]:
            paid[p["digest"]] += 1
    return {"present_by": _text(last), "total": str(total), "paid": {d: str(a) for d, a in sorted(paid.items())}, "returned": str(ceiling - sum(paid.values()))}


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
        self.terms, self.pledge = terms, pledge

    def tick(self, at):
        if instant(at) >= instant(self.until):
            self.end(False)

    def pause(self, begins, at):
        self.tick(begins)
        self.until = _text(moved(instant(self.until), [(instant(begins), instant(at))]))
        self.tick(at)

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
