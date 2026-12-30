"""How the vectors of market.md are checked. GROUPS names the profiles that need each file, and STEPS explains the step words. A profile that includes another one needs the files of both."""
import wwap_core as core
import wwap_market as market
from check_core import forms


def _steps(subject, steps, records=None):
    """Run the steps of one case. A step names a record of the file by its name."""
    out = []
    for step in steps:
        given = {k: (records or {}).get(v, v) if isinstance(v, str) else v for k, v in step.items() if k not in ("do", "expect")}
        try:
            getattr(subject, step["do"])(**given)
            out.append(subject.view())
        except core.Refused as error:
            out.append({"error": error.code})
    return out


def _accepted(function):
    def run(case, records):
        function(case, records)
        return {"accepted": True}
    return run


def _secret(case):
    return None if case["secret"] is None else bytes.fromhex(case["secret"])


def _tickets(case, _):
    secret, names = _secret(case), case["offers"] + ["newcomer"]
    tickets = {n: market.ticket(secret, n) for n in names}
    return {"secret_digest": market.secret_digest(secret, case["call_id"]), "tickets": [tickets[n] for n in names], "order": sorted(case["offers"], key=tickets.get)}


NEXT = "urn:example:next/1"  # an invented extension of a call. Its text says when the next offer is entitled, in place of MKT-014


def _call(c, records):
    """The call that a case names, at a reader that implements the extensions in implements and no others."""
    market.check_call(records[c["call"]], c.get("implements"))
    return records[c["call"]]


def _set_aside(c, records):
    call = _call(c, records)
    ended = c["ended"] + (c["charged_less"] if NEXT in call.get("extensions", {}) else [])
    market.set_aside(call, c["quote"], c["results"], c["at"], ended, c["offer"], c["accepted"])


def _bodies(case, _):
    if not core.fits(case["body"], case["form"]):
        raise core.Refused("MALFORMED", "body")
    return {"accepted": True}


DECIDER, KEEPER, DRAWER, EVIDENCE, BUDGET, BOARD = (["wwap:%s/1" % x] for x in ("call-decider", "call-record-keeper", "call-draw", "evidence-choice", "budget", "board"))
CALL, FINAL = ["wwap:call-issuer/1", "wwap:worker/1"] + DECIDER, ["wwap:final-quote/1"]
GROUPS = {
    "forms": (forms, ["the record types that a profile uses"]),
    "calls": (lambda c, _: market.check_call(c["call"], c.get("implements")), CALL + KEEPER + BOARD),
    "optional-profiles": (lambda c, _: market.check_call(c["call"], profiles=c["profiles"]), CALL),
    "files": (_accepted(lambda c, r: market.check_files(r[c["call"]], [core.unb64(o) for o in c["objects"]])), CALL),
    "parties": (lambda c, r: {"parties": sorted(market.parties(r[c["call"]]))}, CALL),
    "consents": (_accepted(lambda c, r: market.check_consents(r[c["call"]], r[c["offer"]], r[c["order"]], c["consents"], c["notices"])), CALL + KEEPER),
    "permissions": (lambda c, r: {"shown": market.proven(r[c["call"]], c["worker"], c["presentation"], c["permissions"], c["at"], c["ended"])}, CALL),
    "offers": (_accepted(lambda c, r: market.check_offer(_call(c, r), c["offer"], c["at"], c["shown"], c["withdrawn"])), CALL),
    "orders": (_accepted(lambda c, r: market.check_order(r[c["call"]], c["order"], c["worker"], c["deliver_within_seconds"])), CALL + KEEPER),
    "deliveries": (lambda c, r: market.judge_states(r[c["call"]], c["until"], c["arrives"], c["passes"]), CALL),
    "entries": (_accepted(lambda c, r: market.check_entry(r[c["call"]], r[c["offer"]], c["entry"])), CALL),
    "lists": (lambda c, _: _steps(market.OfferList(c["call"]), c["steps"]), DECIDER),
    "rankings": (lambda c, _: {"ranking": market.rank(c["call"], c["offers"], _secret(c), c.get("policy"))}, CALL),
    "results": (_accepted(lambda c, r: market.check_result(r[c["call"]], c["result"], c["offers"], _secret(c), c["policy"], c["withdrawn"], c["entry"])), CALL),
    "tickets": (_tickets, DRAWER),
    "drawers": (lambda c, r: _steps(market.Drawer(c["drawer"], c["asked_by"], c["call_id"], _secret(c)), c["steps"], r), DRAWER),
    "draws": (_accepted(lambda c, r: market.check_draw(r[c["call"]], c["offer_list"], c["draw"], c["result"])), DRAWER),
    "acceptances": (_accepted(_set_aside), CALL + KEEPER),
    "final-quotes": (_accepted(_set_aside), FINAL + KEEPER),
    "purchase-ends": (lambda c, r: {"ended": market.has_ended(r[c["offer"]], r[c["acceptance"]], c["record"])}, CALL + KEEPER),
    "held-calls": (lambda c, r: {"held": market.is_held(r[c["call"]], c["hold"])}, CALL),
    "call-holds": (lambda c, _: _steps(market.CallHold(c["call"]), c["steps"]), KEEPER),
    "policies": (_accepted(lambda c, _: market.check_policy(c["policy"])), EVIDENCE),
    "observation-answers": (lambda c, _: market.observations_in(c["content"].encode()), EVIDENCE),
    "scores": (lambda c, r: market.score(r[c["policy"]], c["worker"], c["observations"], c["given_by"], c["jobs"], c["as_of"], c["setup_since"]), EVIDENCE),
    "shown-scores": (lambda c, _: {"counts": market.counts(c["shown"])}, EVIDENCE),
    "places": (lambda c, _: {"kept": market.kept_places(c["slots"], c["newcomer_ppm"], c["ticket"])}, EVIDENCE),
    "budget-records": (_accepted(lambda c, _: market.check_budget(c["budget"])), BUDGET),
    "budgets": (lambda c, _: _steps(market.Budget(c["budget"]), c["steps"]), BUDGET),
    "budget-accounts": (_accepted(lambda c, _: market.check_account(c["account"])), BUDGET),
    "working-keys": (lambda c, r: market.check_key(r[c["record"]], c["delegation"]), KEEPER + BUDGET),
    "duties": (lambda c, _: {"obliges": market.obliges(c["record"])}, CALL),
    "claims": (lambda c, _: {"valid": market.is_about_these(c["claim"], c["index"].encode())}, CALL + FINAL + KEEPER + DRAWER + EVIDENCE + BUDGET + BOARD),
    "pages": (lambda c, r: market.page(r[c["received"]], c["at"], c["topic"], c["after"], c["max"]), BOARD),
    "list-bodies": (_bodies, BOARD),
    "get-bodies": (_bodies, CALL + BOARD),
}
UNTESTED = {}  # every requirement has a case. check.py names one that has none
STEPS = {
    "tick": "Nothing arrives. The clock of the record keeper shows this instant",
    "offer": "An offer that keeps MKT-007 arrives at the decider. name stands for its digest, and firm is false with subject-to-availability/1",
    "withdraw_offer": "A notice of kind withdrawn about the offer name, signed by the party by, arrives at the decider. A second one is the same notice sent again",
    "draw": "A call and an offer list arrive at the drawer. The result names the list for which it has shown the secret",
    "take": "An accepted offer arrives, and price is what the issuer pays of it",
    "purchase_ended": "This purchase ended without a charge",
    "withdraw_call": "A notice of kind withdrawn about the call arrives. A second one is the same notice sent again",
    "result": "The decider signs the result",
    "empty_ranking": "A result without a ranking arrives at the record keeper",
    "use": "A budget use arrives with its acceptance. ready is false when the quote has subject-to-availability/1, order holds the members of the order that MKT-038 reads, and set_aside is true when the price was set aside before",
    "settlement": "A settlement about a slice of this purchase arrives. to_payee is what it gives the payee, or null when it moves the deadline. The expected value shows only whether MKT-038 refuses it",
    "come_back": "The receipt shows that a purchase has now returned or left unused this much in total",
    "paid_for_a_decision": "A payee has paid this much under TRD-042 for a decision about this purchase",
    "withdraw_budget": "The issuer withdraws the budget",
}
