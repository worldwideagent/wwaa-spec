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
    result = core_forms(case, records)
    trade.check_members(case["record"])
    return result


def shares(case, _):
    return [str(x) for x in trade.split(int(case["amount"]), [int(w) for w in case["weights"]])]


def source_shares(case, _):
    out, total, paid = [], 0, 0
    for sale in case["sales"]:
        total += int(sale)
        out.append(str(trade.source_share(total, case["share_ppm"], paid)))
        paid += int(out[-1])
    return out


def source_charges(case, _):
    return {"charge/1": trade.source_charges(case["payees"], case["sources"])}


def reviews(case, _):
    return trade.needs_review(case["modules"], case["notices"])


def notices_about(case, _):
    return trade.notices_about(case["work"], case["notices"])


def orders(case, _):
    trade.check_order(case["order"], case["consents"], case["payees"], case["terms"], case["at"])
    return {"accepted": True, "latest": trade.longest_hold(case["order"])}


def buyer_keys(case, _):
    trade.check_buyer_key(case["delegation"], case["revoked_at"], case["first_hold"])
    return {"accepted": True}


def order_receipts(case, _):
    return trade.order_receipt(case["slices"], case["refunds"])


def holds(case, _):
    return _steps(trade.Hold(case["order"]), case["steps"])


def trials(case, _):
    subject = trade.Trial(case["trial"], case["order"], case["signed_by"])
    return _steps(subject, case["steps"]) if "steps" in case else {"accepted": True}


def covers(case, _):
    trade.check_cover(case["hold"], case["trial_digest"], case["trial"], case["order"])
    return {"accepted": True}


def accounts(case, _):
    return _steps(trade.Accounts(*(case[m] for m in ("record_keeper", "asset", "free", "receipts", "obligations", "decisions"))), case["steps"])


def debts(case, _):
    return trade.open_part(case["obligation"], case["changes"], case["reductions"], case["payments"])


def passed_debts(case, _):
    return trade.passed_on(case["old"], case["new"], case["released"])


def clearing(case, _):
    trade.check_clearing(case["entries"], case["positions"])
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
    "buyer-keys": (buyer_keys, ["wwap:order-seller/1"]),
    "holds": (holds, ["wwap:record-keeper/1"]),
    "order-receipts": (order_receipts, ["wwap:order-caller/1", "wwap:record-keeper/1"]),
    "accounts": (accounts, ["wwap:record-keeper/1"]),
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
STEPS = {
    "tick": "Nothing arrives. The clock of the record keeper shows this instant",
    "ask": "A lookup arrives from somebody who holds the order",
    "confirm": "The operation of the seller in state accepted arrives",
    "event": "An event record arrives. delegation is that of the working key that signed it, or null when identity keys did",
    "dispute": "A dispute arrives",
    "answer": "An answer to a dispute arrives. digest is that of the answer",
    "decide": "A decision of the arbiter arrives",
    "settle": "The last of the needed settlement records arrives. signers are the issuers of all of them, and delegations maps a signer to the delegation of its working key when it used one",
    "pay": "A payment record arrives. delegation as for an event",
    "allow": "An allowance arrives. signed_by maps each signer to its delegation, or to null when identity keys signed",
    "present": "An offline payment is presented. It keeps the rules of TRD-025",
    "decided": "The decision about a set-off arrives",
    "release": "This party answers a numbered release",
    "others": "The answers of the other parties to a number arrive. agree means that every other party agreed to it, refuse that at least one refused",
    "restored": "This party restores a backup that holds these answers",
    "reminded": "Every other party has sent the answers of this party that it holds",
    "funded": "The result of a funding round arrives",
}
