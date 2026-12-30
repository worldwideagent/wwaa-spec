"""How the vectors of trade.md are checked. GROUPS names the profiles that need each file, and STEPS explains the step words. A profile that includes another one needs the files of both."""
import wwap_core as core
import wwap_trade as trade
from check_core import forms as core_forms


def _steps(subject, steps):
    out = []
    for step in steps:
        given = {k: v for k, v in step.items() if k not in ("do", "expect")}
        try:
            getattr(subject, step["do"])(**given)
            out.append(subject.view())
        except core.Refused as error:
            out.append({"error": error.code})
    return out


def forms(case, records):
    result = core_forms(case, records, core.EXTENSIONS + tuple(trade.EXTENSIONS) + ("pay-out/1",))
    trade.check_members(case["record"])
    return result


def shares(case, _):
    return [str(x) for x in trade.split(int(case["amount"]), [int(w) for w in case["weights"]])]


def source_shares(case, _):
    out, total, paid = [], 0, 0
    for sales in case["sales"]:
        due = []
        for sale in sales if isinstance(sales, list) else [sales]:  # those of an inner list were quoted before one of them was paid
            total += int(sale)
            due.append(trade.source_share(total, case["share_ppm"], paid))
        out, paid = out + [str(x) for x in due], paid + sum(due)
    return out


def source_charges(case, _):
    return {"charge/1": trade.source_charges(case["payees"], case["sources"])}


def reviews(case, _):
    if "use" in case:
        return {"needs_review": trade.check_before_use(case["use"], case["modules"], case["notices"], case["marked"])}
    return trade.needs_review(case["modules"], case["notices"])


def notices_about(case, _):
    return trade.notices_about(case["work"], case["notices"])


def orders(case, _):
    trade.check_order(case["order"], case["consents"], case["payees"], case["terms"], case["at"], case.get("models"), case.get("notices", ()))
    return {"accepted": True, "latest": trade.longest_hold(case["order"])}


def later_deadlines(case, _):
    return {"latest": trade.latest_after(case["order"], case["slice_id"], case["deadline"])}


def arbiters(case, _):
    return trade.before_acceptance(case["order"], case["accepted"])


def buyer_keys(case, _):
    trade.check_buyer_key(case["delegation"], case["revoked_at"], case["first_hold"])
    return {"accepted": True}


def order_receipts(case, _):
    return trade.order_receipt(case["slices"], case["refunds"])


def holds(case, _):
    return _steps(trade.Hold(case["order"]), case["steps"])


def hold_histories(case, _):
    return trade.hold_history(case["subject"], case["issuer"], case["holds"], case["payees"], case["who"])


def trials(case, _):
    subject = trade.Trial(case["trial"], case["order"], case["signed_by"])
    return _steps(subject, case["steps"]) if "steps" in case else {"accepted": True}


def covers(case, _):
    trade.check_cover(case["hold"], case["trial_digest"], case["trial"], case["order"])
    return {"accepted": True}


def accounts(case, _):
    return _steps(trade.Accounts(*(case[m] for m in ("record_keeper", "asset", "free", "receipts", "obligations", "decisions"))), case["steps"])


def key_totals(case, _):
    return {"total": str(trade.check_key_total(case["delegation"], case["done"], case["new"]))}


def debts(case, _):
    return trade.open_part(case["obligation"], case["changes"], case["reductions"], case["payments"])


def passed_debts(case, _):
    return trade.passed_on(case["old"], case["new"], case["released"])


def clearing(case, _):
    trade.check_clearing(case["entries"], case["positions"], case.get("obligations", ()))
    return {"accepted": True}


def reservations(case, _):
    return _steps(trade.Reservation(), case["steps"])


def offline_payments(case, _):
    trade.check_allowance(case["allowance"], case["allowance_signed_by"])
    trade.check_offline_payment(case["allowance"], case["payment"], case["before"], case["spent"])
    return {"accepted": True}


def allowances(case, _):
    return trade.settle_allowance(int(case["ceiling"]), case["overflow"], case["present_by"], case["payments"], case["pauses"])


def double_use(case, _):
    return trade.double_use(int(case["ceiling"]), case["payments"])


def corrections(case, _):
    return trade.after_notices(case["record"], case["notices"], case["others"])


def observers(case, _):
    return trade.independent(case["observations"])


def licences(case, _):
    return trade.check_licence(*(case[m] for m in ("attestation", "issuers", "criterion", "withdrawn", "at", "known_at", "recent_seconds")))


def presentations(case, _):
    trade.check_presentation(case["presentation"], case["records"], case["reader"], case["nonce"], case["at"])
    return {"accepted": True}


def rates(case, _):
    value = trade.counted(case["amount"], case["count_asset"], case["rates"])
    return {"counted": None if value is None else str(value)}


def funding(case, _):
    return trade.funding_result(int(case["minimum"]), case["closes_at"], case["record_keepers"], case["pledges"], case["count_asset"], case["rates"])


def pledge_holds(case, _):
    return _steps(trade.PledgeHold(case["round"], case["pledge"], case["amount"]), case["steps"])


def follow_ups(case, _):
    return {"follow_up_by": trade.follow_up(case["action"], case["notices"])}


def assisted_orders(case, _):
    trade.check_assisted_order(case["order"])
    return {"accepted": True}


GROUPS = {
    "forms": (forms, ["the record types that a profile uses"]),
    "shares": (shares, ["wwap:publication/1", "wwap:caller/1"]),
    "source-shares": (source_shares, ["wwap:publication/1"]),
    "source-charges": (source_charges, ["wwap:publication/1"]),
    "reviews": (reviews, ["wwap:publication/1"]),
    "notice-replies": (notices_about, ["wwap:publication/1"]),
    "orders": (orders, ["wwap:order-caller/1", "wwap:order-seller/1", "wwap:record-keeper/1"]),
    "later-deadlines": (later_deadlines, ["wwap:order-caller/1", "wwap:order-seller/1"]),
    "arbiters": (arbiters, ["wwap:order-caller/1"]),
    "buyer-keys": (buyer_keys, ["wwap:order-seller/1"]),
    "holds": (holds, ["wwap:record-keeper/1"]),
    "hold-histories": (hold_histories, ["wwap:order-caller/1", "wwap:order-seller/1", "wwap:funding-round/1", "wwap:reputation/1"]),
    "order-receipts": (order_receipts, ["wwap:order-caller/1", "wwap:record-keeper/1"]),
    "accounts": (accounts, ["wwap:record-keeper/1"]),
    "key-totals": (key_totals, ["wwap:caller/1"]),
    "debts": (debts, ["wwap:set-off/1"]),
    "passed-debts": (passed_debts, ["wwap:set-off/1"]),
    "clearing": (clearing, ["wwap:set-off/1"]),
    "reservations": (reservations, ["wwap:set-off/1"]),
    "offline-payments": (offline_payments, ["wwap:offline-payment/1"]),
    "allowances": (allowances, ["wwap:offline-payment/1"]),
    "double-use": (double_use, ["wwap:offline-payment/1"]),
    "corrections": (corrections, ["wwap:reputation/1"]),
    "observers": (observers, ["wwap:caller/1"]),
    "licences": (licences, ["wwap:reputation/1"]),
    "presentations": (presentations, ["wwap:reputation/1"]),
    "trials": (trials, ["wwap:reputation/1", "wwap:record-keeper/1"]),
    "covers": (covers, ["wwap:reputation/1"]),
    "rates": (rates, ["wwap:funding-round/1"]),
    "funding": (funding, ["wwap:funding-round/1"]),
    "pledge-holds": (pledge_holds, ["wwap:funding-round/1", "wwap:record-keeper/1"]),
    "follow-ups": (follow_ups, ["wwap:assisted-action/1"]),
    "assisted-orders": (assisted_orders, ["wwap:assisted-action/1"]),
}
UNTESTED = {  # requirements without a case, each with the reason. check.py prints them
    "TRD-013": "It is about the plans of a record keeper for the end of its service. No message shows them.",
    "TRD-035": "It says when a claim may be made. The claim is made about these files and is not in them.",
    "TRD-055": "It says what a decision does not do outside this protocol, and what software shows a person. No message shows it.",
    "TRD-041": "It says where each record is sent. The rules for each record are tested with the record.",
}
STEPS = {
    "tick": "Nothing arrives. The clock of the record keeper shows this instant. For a hold, noted is its newest note under WIR-057, and is left out when it has made one after every date up to this instant",
    "ask": "A lookup arrives from somebody who has the order. The record keeper stored the order before, unless the case says otherwise",
    "confirm": "The operation of the seller in state accepted arrives",
    "event": "An event record arrives. delegation is that of the working key that signed it, or null when identity keys did. When confirmed is false, the record keeper lost records and has not checked this delegation with its identity since then",
    "dispute": "A dispute arrives. digest is that of the dispute, and is left out when only one with its dispute_id arrives",
    "answer": "An answer to a dispute, or later evidence of the person who opened it, arrives. digest is that of the record",
    "decide": "A decision of the arbiter arrives. issued_at is left out when it was signed at this instant",
    "withdraw": "A notice of kind withdrawn arrives from a person about its own consent to the order",
    "settle": "One settlement record arrives. delegation as for an event",
    "pay": "A payment record arrives. delegation as for an event",
    "sent": "The money of a payment out has left. paper is the wwap.paid-out that says so",
    "not_sent": "The record keeper has not sent the money of this payment out and will not send it",
    "taken_back": "Before the end of its rule a bank takes back what this owner had paid in and could use at once",
    "allow": "An allowance arrives. signed_by maps each signer to its delegation, or to null when identity keys signed",
    "present": "An offline payment is presented. It keeps the rules of TRD-025 that the payment and the allowance show. named is the record that pays names, and is left out when none came with it. A purchase also came with its quote and its answer. answer holds the extensions of the answer when it has some, and delegation is that of the working key that signed the acceptance",
    "list_open": "This owner asks with a question of WIR-055. The record keeper settles every allowance whose present_by has passed, and then signs the list",
    "revoke": "A revocation of this delegation takes effect at the record keeper",
    "decided": "The decision about a set-off arrives",
    "release": "This party answers a numbered release",
    "others": "The answers of the other parties to a number arrive. agree means that every other party agreed to it, refuse that at least one refused",
    "restored": "This party restores a backup that holds these answers",
    "reminded": "Every other party has sent the answers of this party that it holds",
    "funded": "The result of a funding round arrives",
}
