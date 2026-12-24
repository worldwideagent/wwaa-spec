#!/usr/bin/env python3
"""Write the WWAP Trade test vectors: python3 standard/tools/make_trade_vectors.py

These cases test decisions, so they show only the members that a rule uses. Signatures, digests and
record structure are tested by the core vectors and the schemas. Names such as "maker" stand for identities.
"""

import itertools
import json
import os
import sys

from wwap_core import HERE, SCHEMAS, b64, key_id
from wwap_trade import independent, name

OUT = os.path.join(HERE, "vectors", "trade")


def write(group, about, cases):
    assert len({c["id"] for c in cases}) == len(cases)
    head = {"document": "WWAP-TRADE", "document_version": 1, "group": group, "about": about}
    text = json.dumps(head, indent=1)[:-2] + ',\n "cases": [\n' + ",\n".join("  " + json.dumps(c) for c in cases) + "\n ]\n}\n"
    json.loads(text)
    with open(os.path.join(OUT, group + ".json"), "w", encoding="utf-8") as file:
        file.write(text)
    print(f"{group}: {len(cases)} cases")


def refused(code):
    return {"error": code}


def on(text):
    """An instant in 2027. "01-20" is midnight, "01-20T09" the full hour."""
    day, _, time = text.partition("T")
    return f"2027-{day}T{':'.join((time.split(':') if time else []) + ['00'] * 3)[:8]}Z"


NOT_NOW, NOT_YOU, WRONG = refused("NOT_CURRENT"), refused("NOT_AUTHORIZED"), refused("BINDING_MISMATCH")


def working_key(purposes, limit, total="0", keeper=None, asset="fiat:EUR", **more):
    return {**more, "purposes": purposes.split(), "limits": [{"asset_id": asset, "exponent": 2, "record_keeper": keeper, "max_per_operation": str(limit), "max_total": str(total)}] if limit else []}


# Values for members whose schema alone does not show a sensible example.
EXAMPLES = {"version": 1, "issued_at": "2026-12-22T10:00:00Z", "expires_at": "2026-12-22T10:05:00Z", "recorded_at": "2026-12-22T10:01:00Z", "decide_by": "2027-01-10T00:00:00Z",
            "closes_at": "2027-01-05T00:00:00Z", "give_up_at": "2027-01-20T00:00:00Z", "present_by": "2027-01-20T00:00:00Z", "deadline": "2027-02-01T00:00:00Z", "until": "2027-02-01T00:00:00Z",
            "confirm_by": "2026-12-23T00:00:00Z", "media_type": "text/plain; charset=utf-8", "asset_id": "fiat:EUR", "exponent": 6, "language": "en", "delta": "-5",
            "holder": {"key_id": key_id("slh-dsa-shake-128f", bytes(32)), "suite": "slh-dsa-shake-128f", "public_key": b64(bytes(32))},
            "signatures": [{"suite": "urn:example:form-only/1", "key_id": "k" + "0" * 32, "value": "AAAA"}]}


def example(rule, member, document):
    """One value that a schema rule allows. It shows the form of a record, not a sensible trade."""
    if member in EXAMPLES:
        return EXAMPLES[member]
    if "$ref" in rule:
        home, kind = rule["$ref"].split("#/$defs/")
        document = {"urn:wwap:schema:core:1": "core", "urn:wwap:schema:trade:1": "trade"}.get(home, document)
        made = {"digest": lambda: name(member), "identifier": lambda: member.replace("_", "-") + "-1", "counter": lambda: "5", "instant": lambda: "2026-12-22T10:00:00Z",
                "name": lambda: "example-name", "asset_id": lambda: "fiat:EUR"}.get(kind)
        return made() if made else example(SCHEMAS[document]["$defs"][kind], member, document)
    if "const" in rule or "enum" in rule:
        return rule["const"] if "const" in rule else rule["enum"][0]
    if "anyOf" in rule:
        return example(rule["anyOf"][0], member, document)
    if rule["type"] == "object":
        return {k: example(v, k, document) for k, v in rule["properties"].items() if k in rule["required"]}
    if rule["type"] == "array":
        made = [example(rule["items"], member, document) for _ in range(max(1, rule.get("minItems", 1)))]
        return [dict(item, party=name(f"party {i}")) if "party" in item else item for i, item in enumerate(made)]
    return {"boolean": True, "integer": rule.get("minimum", 1)}.get(rule["type"], "Text of " + member.replace("_", " "))


TWO_SIGNERS = {"signatures": EXAMPLES["signatures"] + [{"suite": "urn:example:form-only/1", "key_id": "k" + "1" * 32, "value": "AAAA"}]}
FITTING = {"hold": {"slices": [{"slice_id": "slice-1", "state": "waiting", "result": None, "until": on("02-01"), "held": "5", "released": "0", "returned": "0"}]}, "settlement": {"deadline": None}, "observation": {"acceptance_digest": None},
           "work-terms": {"share_ppm": 30000}, "funding-round": {"rates": [{"asset_id": "credit:guild", "exponent": 0, "numerator": "5", "denominator": "5"}]},
           "attestation": {"claims": [{"name": "Repairs that held for a year", "unit": "job", "exponent": None, "count": "47", "out_of": "50"}]}, "allowance": TWO_SIGNERS, "trial": TWO_SIGNERS}


def forms():
    case = lambda i, rule, expect, record: {"id": i, "requirements": ["TRD-" + rule], "expected_type": record["type"], "record": record, "expect": expect}
    rules = {"module": "001", "notice": "002", "work-terms": "004", "order": "006", "order-consent": "008", "hold": "010", "event": "014", "dispute": "015", "dispute-answer": "044", "decision": "016",
             "settlement": "038", "payment": "042", "payment-result": "042", "obligation": "019", "obligation-change": "036", "clearing-proposal": "020", "clearing-consent": "022", "clearing-decision": "023",
             "clearing-release": "037", "allowance": "024", "offline-payment": "025", "payment-presented": "026", "observation": "028", "attestation": "039", "presentation": "039", "trial": "030",
             "funding-round": "031", "pledge": "031", "funding-result": "032", "assisted-action": "033"}
    kinds = [k[5:] for k in SCHEMAS["trade"]["$defs"] if k.startswith("wwap.")]
    assert sorted(kinds) == sorted(rules), set(kinds) ^ set(rules)
    good, malformed = {"accepted": True}, refused("MALFORMED")
    records, cases = {}, []
    for kind in kinds:
        record = records[kind] = {**example(SCHEMAS["trade"]["$defs"]["wwap." + kind], "", "trade"), **FITTING.get(kind, {})}
        gone = [m for m in record if m not in ("type", "version", "signatures")][-1]
        cases += [case(kind, rules[kind], good, record), case(kind + "-with-unknown-member", rules[kind], malformed, {**record, "note": "hello"}),
                  case(kind + "-without-" + gone.replace("_", "-"), rules[kind], malformed, {k: v for k, v in record.items() if k != gone})]
    other = lambda i, kind, expect, rule=None, **changes: case(i, rule or rules[kind], expect, {**records[kind], **changes})
    row = dict(FITTING["hold"]["slices"][0])
    hold = lambda i, expect, *changes, **more: other(i, "hold", expect, slices=[dict(row, slice_id=f"slice-{n}", **c) for n, c in enumerate(changes, 1)], **more)
    claim = lambda i, expect, **changes: other(i, "attestation", expect, claims=[{**records["attestation"]["claims"][0], **changes}])
    rates = lambda i, expect, *assets: other(i, "funding-round", expect, rates=[dict(records["funding-round"]["rates"][0], asset_id=a) for a in assets])
    paid = {"held": "0", "released": "5"}
    two = sorted((name("record a"), name("record b")))
    cases += [
        other("consent-of-an-arbiter", "order-consent", good, slice_ids=[], events=[]), other("consent-with-events-not-sorted", "order-consent", malformed, events=["slice-2", "slice-1"]),
        hold("hold-stated", good, {"state": "stated", "result": "met"}), hold("hold-stopped-after-an-event", good, {"state": "stopped", "result": "not-met"}), hold("hold-stopped-before-an-event", good, {"state": "stopped"}),
        hold("hold-final", good, {"state": "final", "result": "met", "until": None, **paid}, state="finished"), hold("hold-final-with-a-date", WRONG, {"state": "final", "result": "met", **paid}, state="finished"),
        hold("hold-final-without-a-result", WRONG, {"state": "final", "until": None, **paid}, state="finished"), hold("hold-stated-without-a-result", WRONG, {"state": "stated"}),
        hold("hold-waiting-with-a-result", WRONG, {"result": "met"}), hold("hold-waiting-without-a-date", WRONG, {"until": None}),
        hold("hold-without-an-order", good, {}, acceptance_digest=None, state="confirmed"), hold("hold-without-an-order-is-never-reserved", WRONG, {}, acceptance_digest=None, state="reserved"),
        hold("hold-without-an-order-has-one-slice", WRONG, {}, {}, acceptance_digest=None, state="confirmed"), hold("hold-without-an-order-that-can-fill-again", good, paid, acceptance_digest=None, state="confirmed"),
        other("settlement-with-a-new-deadline", "settlement", good, to_payee=None, to_caller=None, deadline=on("03-01")), other("settlement-with-amounts-and-a-deadline", "settlement", WRONG, deadline=on("03-01")),
        other("work-terms-without-a-share", "work-terms", good, share_ppm=0, payees=[]), other("work-terms-with-payees-of-nothing", "work-terms", WRONG, share_ppm=0),
        other("work-terms-with-a-share-for-nobody", "work-terms", WRONG, "005", payees=[]),
        rates("round-with-two-rates", good, "credit:guild", "credit:hour"), rates("round-with-rates-not-sorted", malformed, "credit:hour", "credit:guild"), rates("round-with-two-rates-for-one-asset", malformed, "credit:guild", "credit:guild"),
        rates("round-with-a-rate-for-its-own-count-asset", WRONG, "fiat:EUR"), other("round-that-gives-up-before-the-decision", "funding-round", WRONG, give_up_at=on("01-10")),
        other("payment-without-a-debt", "payment", good, **{"for": None}),
        other("offline-payment-first", "offline-payment", good, sequence="1", previous=None), other("offline-payment-first-with-one-before-it", "offline-payment", WRONG, sequence="1"),
        other("offline-payment-that-pays-nothing-named", "offline-payment", good, pays=None), other("offline-payment-with-two-signatures", "offline-payment", malformed, **TWO_SIGNERS),
        other("payment-presented-before-the-settlement", "payment-presented", good, total=None, paid=None), other("payment-presented-with-half-a-settlement", "payment-presented", WRONG, paid=None),
        other("observation-of-a-purchase", "observation", good, acceptance_digest=name("acceptance_digest"), order_digest=None), other("observation-with-two-names-for-the-job", "observation", WRONG, acceptance_digest=name("acceptance_digest")),
        claim("claim-in-money", good, unit="fiat:EUR", exponent=2), claim("claim-in-an-asset-without-a-colon", good, unit="TOKEN-A", exponent=0), claim("claim-in-an-asset-without-an-exponent", WRONG, unit="TOKEN-A"),
        claim("claim-of-jobs-with-an-exponent", WRONG, exponent=2), claim("claim-in-an-own-unit", good, unit="https://example.org/units/square-metre"), claim("claim-with-an-unknown-word", WRONG, unit="hours"),
        other("presentation-for-600-seconds", "presentation", good, expires_at="2026-12-22T10:10:00Z", records=two), other("presentation-for-601-seconds", "presentation", malformed, expires_at="2026-12-22T10:10:01Z"),
        other("presentation-with-records-not-sorted", "presentation", malformed, records=two[::-1]),
        other("assisted-action-without-a-second-observer", "assisted-action", good, second_observer=None), other("assisted-action-without-a-date-to-follow-up", "assisted-action", malformed, "034", follow_up_by=None),
        other("assisted-action-on-an-own-channel", "assisted-action", good, channel="https://example.org/channels/radio"), other("assisted-action-on-an-unknown-channel", "assisted-action", malformed, channel="radio"),
    ]
    write("forms", "The structure of one record of each type, and members that have to fit each other. The values show the form only, and the signatures are placeholders in an unknown suite.", cases)


def debts():
    change = lambda number, amount, left, at, kind="paid", issuer="ana", previous=None: {
        "digest": f"change-{number}", "issuer": issuer, "sequence": str(number), "previous": previous or (f"change-{number - 1}" if number > 1 else None), "kind": kind,
        "amount": str(amount), "open": str(left), "recorded_at": f"2026-12-{at}T00:00:00Z"}
    cut = lambda amount, at: {"decision": f"set-off-{at}", "amount": str(amount), "recorded_at": f"2026-12-{at}T00:00:00Z"}
    booked = lambda amount, at: {"payment": f"payment-{at}", "amount": str(amount), "recorded_at": f"2026-12-{at}T00:00:00Z"}
    offline = lambda amount, at: {"offline_payment": f"offline-{at}", "amount": str(amount), "recorded_at": f"2026-12-{at}T00:00:00Z"}
    case = lambda i, expect, *changes, reductions=(), payments=(), can_expire=False: {
        "id": i, "requirements": ["TRD-019", "TRD-036"] + sorted({"TRD-026" if "offline_payment" in p else "TRD-042" for p in payments}), "obligation": {"debtor": "ben", "creditor": "ana", "amount": "100", "can_expire": can_expire}, "changes": list(changes),
        "reductions": list(reductions), "payments": list(payments), "expect": expect}
    write("debts", "What is still open of one debt of 100 that ben owes to ana. reductions come from set-offs that were committed. payments were booked by a record keeper, or are what it paid in a settlement for an offline payment that names this debt. can_expire says whether the agreement behind the debt states an expiry.", [
        case("nothing-happened", "100"), case("paid-in-two-parts", "0", change(1, 40, 60, "10"), change(2, 60, 0, "11")), case("released", "0", change(1, 100, 0, "10", "released")),
        case("set-off-and-payment", "20", change(1, 50, 20, "12"), reductions=[cut(30, "11")]), case("set-off-after-a-payment", "40", change(1, 50, 50, "10"), reductions=[cut(10, "11")]),
        case("payment-ignores-the-set-off", WRONG, change(1, 50, 50, "12"), reductions=[cut(30, "11")]), case("more-than-is-open", WRONG, change(1, 40, 60, "10"), change(2, 70, 0, "11")),
        case("the-debtor-cannot-release-itself", NOT_YOU, change(1, 100, 0, "10", "released", "ben")), case("a-change-is-missing", WRONG, change(1, 40, 60, "10"), change(3, 10, 50, "11", previous="change-2")),
        case("change-names-another-one-before-it", WRONG, change(1, 40, 60, "10"), change(2, 10, 50, "11", previous="change-9")), case("expiry-that-was-never-agreed", WRONG, change(1, 100, 0, "10", "expired")),
        case("expiry-that-was-agreed", "0", change(1, 100, 0, "10", "expired"), can_expire=True), case("paid-through-a-record-keeper", "70", payments=[booked(30, "10")]),
        case("cash-after-a-booked-payment", "50", change(1, 20, 50, "11"), payments=[booked(30, "10")]), case("cash-that-ignores-a-booked-payment", WRONG, change(1, 20, 80, "11"), payments=[booked(30, "10")]),
        case("booked-more-than-is-open", WRONG, change(1, 80, 20, "10"), payments=[booked(30, "11")]), case("paid-offline", "0", payments=[offline(100, "10")]),
        case("offline-payment-that-was-paid-in-part", "60", payments=[offline(40, "10")]), case("cash-that-ignores-an-offline-payment", WRONG, change(1, 20, 80, "11"), payments=[offline(40, "10")]),
    ])
    old = {"digest": name("old debt"), "debtor": "ben", "creditor": "ana", "open": "100"}
    new = lambda amount, **more: {"debtor": "ben", "creditor": "cem", "amount": str(amount), "source": old["digest"], **more}
    case = lambda i, expect, new, released: {"id": i, "requirements": ["TRD-019"], "old": old, "new": new, "released": str(released), "expect": expect}
    write("passed-debts", "ben owes 100 to ana, and ana passes the claim on to cem. new is the debt that ben signed for cem. released is what ana signed as released in a change that names new in its evidence, or 0. The result says whom ben pays and how much.", [
        case("passed-on", {"cem": "100"}, new(100), 100), case("a-part-is-passed-on", {"ana": "70", "cem": "30"}, new(30), 30), case("the-old-creditor-has-not-released", {"ana": "100"}, new(100), 0),
        case("made-for-another-debt", WRONG, new(100, source=name("another debt")), 100), case("signed-by-another-debtor", WRONG, new(100, debtor="dia"), 100),
    ])


def search(observations):
    """TRD-029 word by word: try every choice. Slow, and used to check the reference and the expected numbers."""
    pairs = sorted({(o["owner"], o["job"]) for o in observations})
    fits = lambda chosen: len({o for o, _ in chosen}) == len(chosen) == len({j for _, j in chosen})
    return max(n for n in range(len(pairs) + 1) if any(fits(chosen) for chosen in itertools.combinations(pairs, n)))


def observers():
    every = [{"issuer": o, "owner": o, "job": j} for o in ("ana", "ben", "cem") for j in ("job-1", "job-2", "job-3", "job-4")]
    known = {}
    for size in range(len(every) + 1):
        for chosen in itertools.combinations(range(len(every)), size):
            known[chosen] = search([every[i] for i in chosen])
            assert known[chosen] == independent([every[i] for i in chosen]) and all(known[chosen[:i] + chosen[i + 1:]] <= known[chosen] for i in range(size))
    case = lambda i, expect, *found: {"id": i, "requirements": ["TRD-029"], "observations": [{"issuer": a, "owner": o, "job": j} for a, o, j in found], "expect": expect}
    yards = [(f"yard-{n}", f"yard-{n}", f"job-{n}") for n in range(1, 6)]
    cases = [
        case("none", 0), case("three-strangers", 3, ("a", "ana", "job-1"), ("b", "ben", "job-2"), ("c", "cem", "job-3")), case("one-owner-with-many-names", 1, ("a", "ana", "job-1"), ("a2", "ana", "job-2"), ("a3", "ana", "job-3")),
        case("two-reports-on-one-job", 1, ("a", "ana", "job-1"), ("b", "ben", "job-1")), case("four-reports-on-two-jobs", 2, ("a", "ana", "job-1"), ("b", "ben", "job-1"), ("b2", "ben", "job-2"), ("c", "cem", "job-2")),
        case("one-owner-two-reports-and-one-stranger", 3, ("a", "ana", "job-1"), ("a2", "ana", "job-2"), ("b", "ben", "job-3"), ("c", "cem", "job-3"), ("d", "dia", "job-4")),
        case("a-late-report-does-not-join-two-others", 2, ("a", "ana", "job-1"), ("b", "ben", "job-2"), ("a2", "ana", "job-2")),
        case("the-first-choice-has-to-move", 2, ("a", "ana", "job-1"), ("a2", "ana", "job-2"), ("b", "ben", "job-1")),
        case("two-choices-have-to-move", 3, ("a", "ana", "job-1"), ("a2", "ana", "job-2"), ("b", "ben", "job-2"), ("b2", "ben", "job-3"), ("c", "cem", "job-1")),
        case("five-yards", 5, *yards), case("one-observer-reports-on-every-job", 5, *yards, *(("x", "inspector", job) for _, _, job in yards)),
        case("more-owners-than-jobs", 2, *((o, o, j) for o in ("ana", "ben", "cem", "dia") for j in ("job-1", "job-2"))),
    ]
    assert all(search(c["observations"]) == c["expect"] for c in cases)
    write("observers", "Observations about one subject. The result is the largest number of them that can be chosen so that no two have one job or one owner. owner is what the reader knows about who controls the issuer.", cases)


def shares():
    case = lambda i, amount, weights, expect: {"id": i, "requirements": ["TRD-040"], "amount": str(amount), "weights": [str(w) for w in weights], "expect": [str(x) for x in expect]}
    large = 10 ** 38 - 1
    write("shares", "An integer amount shared by weights, in the order of the terms.", [
        case("no-remainder", 100, [50, 30, 20], [50, 30, 20]), case("equal-remainders-follow-the-order", 100, [1, 1, 1], [34, 33, 33]),
        case("largest-remainder-first", 10, [6, 7, 8], [3, 3, 4]), case("a-weight-of-zero", 7, [0, 1, 1], [0, 4, 3]), case("fewer-units-than-shares", 2, [1, 1, 1], [1, 1, 0]),
        case("no-weights", 9, [0, 0], [0, 0]), case("no-amount", 0, [3, 4], [0, 0]), case("one-payee", 9, [5], [9]),
        case("needs-exact-integers", large, [large, large - 1], [5 * 10 ** 37, 5 * 10 ** 37 - 1]),
    ])
    case = lambda i, sales, expect, ppm=30000: {"id": i, "requirements": ["TRD-005"], "share_ppm": ppm, "sales": [str(x) for x in sales], "expect": [str(x) for x in expect]}
    write("source-shares", "What each sale under the same terms adds to the share of a source.", [
        case("small-sales-add-up", [10] * 7, [0, 0, 0, 1, 0, 0, 1]), case("one-large-sale", [1000], [30]), case("no-share", [1000, 5], [0, 0], 0), case("everything", [3, 4], [3, 4], 1000000),
        case("different-sizes", [33, 1, 66, 500], [0, 1, 2, 15]),
    ])
    payees = [{"identity": who, "role": role, "amount": amount, "source": source and name(source)} for who, role, amount, source in (
        ("writer", "provider", "210", None), ("lab", "source", "60", "map"), ("museum", "source", "30", "map"), ("diver", "source", "6", "photo"))]
    case = lambda i, expect, *listed: {"id": i, "requirements": ["TRD-005"], "payees": payees, "sources": [name(s) for s in listed], "expect": {"charge/1": expect}}
    write("source-charges", "The payees of a quote, each with the source that it is paid for, and the sources that the answer lists. The result is the extension of the answer. null means that the answer does not carry it, because the whole price is charged.", [
        case("every-source-was-used", None, "map", "photo"), case("one-source-was-left-out", ["210", "60", "30", "0"], "map"), case("a-source-with-two-payees-was-left-out", ["210", "0", "0", "6"], "photo"),
        case("no-source-was-used", ["210", "0", "0", "0"]), case("a-source-without-a-share-changes-nothing", None, "map", "photo", "weather"),
    ])


def reviews():
    a, b, c, d = (name(x) for x in "abcd")
    works = {a: {"issuer": "lab", "sources": []}, b: {"issuer": "writer", "sources": [a]}, c: {"issuer": "shop", "sources": [b]}, d: {"issuer": "other", "sources": []}}
    case = lambda i, expect, *notices: {"id": i, "requirements": ["TRD-002", "TRD-003"], "modules": works, "notices": list(notices), "expect": sorted(expect)}
    note = lambda kind, subject, issuer: {"digest": name(kind + subject + issuer), "kind": kind, "subject": subject, "issuer": issuer}
    mistake = note("withdrawn", a, "lab")
    write("reviews", "Stored work, its sources and the notices received. The result lists the items that need a new check.", [
        case("correction-reaches-the-whole-chain", [b, c], note("corrected", a, "lab")), case("withdrawal", [c], note("withdrawn", b, "writer")),
        case("someone-else-cannot-withdraw", [], note("withdrawn", a, "rival")), case("dispute-has-no-automatic-effect", [], note("disputed", a, "rival")),
        case("withdrawal-taken-back", [], mistake, note("reinstated", mistake["digest"], "lab")), case("only-the-issuer-takes-it-back", [b, c], mistake, note("reinstated", mistake["digest"], "rival")),
        case("another-notice-still-counts", [b, c], mistake, note("reinstated", mistake["digest"], "lab"), note("corrected", a, "lab")),
        case("confirmation-has-no-automatic-effect", [], note("confirmed", a, "lab")), case("nothing-depends-on-it", [], note("corrected", d, "other")),
        case("corrected-item-also-depends-on-a-corrected-source", [b, c], note("corrected", a, "lab"), note("corrected", b, "writer")), case("corrected-item-also-depends-on-a-withdrawn-source", [b, c], note("withdrawn", a, "lab"), note("corrected", b, "writer")),
    ])
    own, source, foreign = note("corrected", b, "writer"), note("withdrawn", a, "lab"), note("corrected", d, "other")
    case = lambda i, expect, *known: {"id": i, "requirements": ["TRD-003"], "work": {"digest": b, "issuer": "writer", "sources": [a]}, "notices": list(known), "expect": sorted(n["digest"] for n in expect)}
    write("notice-replies", "A buyer sends an answer back to its issuer. notices are those that the issuer knows. The result lists those that it returns.", [
        case("nothing-is-known", []), case("about-the-answer-itself", [own], own), case("about-a-source", [source], source), case("about-both", [own, source], own, source), case("about-something-else", [], foreign),
        case("a-dispute-by-somebody-else", [note("disputed", b, "rival")], note("disputed", b, "rival")),
    ])


def table(**changes):
    def part(slice_id, payee, amount, event, by, deadline, silent, needs=()):
        return {"slice_id": slice_id, "payee": payee, "role": payee, "amount": amount, "event": event, "event_by": by, "deadline": deadline,
                "if_silent": silent, "depends_on": list(needs)}

    order = {"order_id": "table-1", "issuer": "maker", "caller": "buyer", "price": {"asset_id": "fiat:EUR", "exponent": 2, "amount": "138000"},
             "record_keeper": "keeper", "arbiter": "arbiter", "decide_within_seconds": 604800, "if_undecided": "caller", "object_within_seconds": 0, "confirm_by": "2027-01-04T12:00:00Z",
             "slices": [part("carriage", "carrier", "16000", "delivered", "buyer", "2027-02-10T00:00:00Z", "release"),
                        part("design", "designer", "7000", "used", "maker", "2027-02-01T00:00:00Z", "release"),
                        part("making", "maker", "115000", "dispatched", "carrier", "2027-02-01T00:00:00Z", "return")]}
    order.update(changes)
    return order


def orders():
    consent = lambda slice_ids, events: {"slice_ids": slice_ids.split(), "events": events.split()}
    agreed = {"arbiter": consent("", ""), "carrier": consent("carriage", "making"), "designer": consent("design", "")}
    shown = [{"identity": s["payee"], "role": s["role"], "amount": s["amount"]} for s in table()["slices"]]

    def case(i, expect, order, consents=agreed, payees=shown, terms=None, at=on("01-03")):
        return {"id": i, "requirements": ["TRD-006", "TRD-007", "TRD-008", "TRD-009"], "order": order, "consents": consents, "payees": payees, "terms": terms or [], "at": at, "expect": expect}

    def swap(slice_id, order=None, **changes):
        order = order or table()
        return dict(order, slices=[dict(s, **changes) if s["slice_id"] == slice_id else s for s in order["slices"]])

    good = lambda latest: {"accepted": True, "latest": latest}
    fine, with_four = good("2027-03-03T00:00:00Z"), good("2027-03-10T00:00:00Z")
    cycle = table(slices=[dict(s, depends_on=[{"carriage": "design", "design": "making", "making": "carriage"}[s["slice_id"]]]) for s in table()["slices"]])
    without = lambda who, **others: {**{k: v for k, v in agreed.items() if k != who}, **others}

    # The design is a published work with its own terms: 50,000 parts per million of a table for 1,400.00
    built = swap("design", swap("making", table(price={"asset_id": "fiat:EUR", "exponent": 2, "amount": "140000"}), amount="117000"), role="source")
    on_built = [{"identity": s["payee"], "role": s["role"], "amount": s["amount"]} for s in built["slices"]]
    owner = lambda who, weight=1: {"identity": who, "role": "source", "weight": str(weight)}
    offer = lambda **changes: {"issuer": "designer", "share_ppm": 50000, "payees": [owner("designer")], "record_keepers": ["keeper"], "accept_until": None, **changes}
    source = lambda i, expect, *terms, order=built, consents=without("designer"), payees=on_built, **more: case(i, expect, order, consents, payees, list(terms), **more)

    def shared(i, expect, designer, museum, *terms):
        """The museum gets a slice of its own beside the designer. The maker gets what is left."""
        carriage, design, making = built["slices"]
        slices = [carriage, dict(design, amount=str(designer)), dict(design, slice_id="drawing", payee="museum", amount=str(museum)), dict(making, amount=str(124000 - designer - museum))]
        return source(i, expect, *terms, order=dict(built, slices=slices), payees=[{"identity": s["payee"], "role": s["role"], "amount": s["amount"]} for s in slices])

    halves = offer(payees=[owner("designer"), owner("museum")])
    fee = table(slices=[dict(table()["slices"][0], amount="15000"), table()["slices"][1], dict(table()["slices"][0], slice_id="fee", payee="arbiter", role="provider", amount="1000"), table()["slices"][2]])
    with_fee = [{"identity": s["payee"], "role": s["role"], "amount": s["amount"]} for s in fee["slices"]]
    write("orders", "An order, the consents, and the payees that the quote shows. at is the instant at which the record keeper checks. terms holds the work-terms that the caller sends in place of consents. "
          "latest is the last instant at which money can be held when the record keeper has no pause.", [
        case("three-payees", fine, table()), case("with-time-for-objections", good("2027-03-05T00:00:00Z"), table(object_within_seconds=172800)),
        case("without-an-arbiter", good("2027-02-10T00:00:00Z"), table(arbiter=None), without("arbiter")), case("amounts-do-not-add-up", WRONG, swap("design", amount="7001")),
        case("empty-slice", WRONG, swap("design", amount="0")), case("unknown-dependency", WRONG, swap("design", depends_on=["paint"])), case("cycle", WRONG, cycle),
        case("payee-did-not-agree", NOT_YOU, table(), without("designer")), case("arbiter-did-not-agree", NOT_YOU, table(), without("arbiter")),
        case("person-who-states-an-event-did-not-agree", NOT_YOU, swap("design", event_by="workshop")),
        case("person-who-states-an-event-agreed", fine, swap("design", event_by="workshop"), dict(agreed, workshop=consent("", "design"))),
        case("consent-to-one-slice-more", WRONG, table(), dict(agreed, carrier=consent("carriage making", "making"))), case("consent-that-leaves-out-an-event", WRONG, table(), dict(agreed, carrier=consent("carriage", ""))),
        case("consent-that-leaves-out-a-slice", WRONG, table(), dict(agreed, designer=consent("", ""))), case("consent-to-an-event-that-somebody-else-states", WRONG, table(), dict(agreed, arbiter=consent("", "making"))),
        case("slices-not-sorted", refused("MALFORMED"), table(slices=table()["slices"][::-1])),
        case("deadline-before-confirmation", WRONG, swap("design", deadline="2027-01-04T12:00:00Z")), case("quote-shows-other-amounts", WRONG, table(), payees=[dict(shown[0], amount="23000"), dict(shown[1], amount="0"), shown[2]]),
        case("quote-splits-one-payee", fine, table(), payees=[shown[0], shown[1], dict(shown[2], amount="15000"), dict(shown[2], amount="100000")]),
        case("arbiter-is-the-buyer", WRONG, table(arbiter="buyer"), without("arbiter")), case("arbiter-is-the-maker", WRONG, table(arbiter="maker"), without("arbiter")), case("arbiter-is-paid-by-the-order", WRONG, fee, dict(agreed, arbiter=consent("fee", "")), with_fee),
        source("terms-of-a-source-count-as-consent", fine, offer()), source("source-gets-more-than-its-terms-ask", fine, offer(share_ppm=49999)), source("source-gets-one-unit-too-little", NOT_YOU, offer(share_ppm=50008)),
        shared("terms-with-two-payees", with_four, 3500, 3500, halves), shared("the-odd-unit-can-go-to-either-of-them", with_four, 3500, 3501, offer(share_ppm=50008, payees=halves["payees"])), shared("two-payees-together-get-too-little", NOT_YOU, 3500, 3500, offer(share_ppm=50008, payees=halves["payees"])),
        shared("one-of-two-payees-gets-too-little", NOT_YOU, 3499, 3501, halves), shared("terms-of-two-sources", with_four, 4200, 2800, offer(share_ppm=30000), offer(share_ppm=20000, issuer="museum", payees=[owner("museum")])),
        source("one-payment-does-not-pay-two-sources", NOT_YOU, offer(), offer(issuer="lab")),
        source("terms-end-at-this-instant", fine, offer(accept_until=on("01-03"))), source("terms-have-ended", NOT_YOU, offer(accept_until="2027-01-02T23:59:59Z")),
        source("terms-with-another-record-keeper", NOT_YOU, offer(record_keepers=["bank"])), source("terms-that-name-somebody-else", NOT_YOU, offer(payees=[owner("museum")])),
        source("source-that-states-its-own-event", NOT_YOU, offer(), order=swap("design", built, event_by="designer")),
        source("source-that-is-also-the-arbiter", WRONG, offer(), order=dict(built, arbiter="designer"), consents={"carrier": agreed["carrier"]}),
        source("terms-of-somebody-who-is-no-source", NOT_YOU, offer(), order=swap("design", built, role="designer"), payees=[dict(p, role="designer") if p["identity"] == "designer" else p for p in on_built]),
    ])
    case = lambda i, expect, first_hold, starts="2026-12-01T00:00:00Z", ends=on("01-10"), revoked=None: {
        "id": i, "requirements": ["TRD-011"], "delegation": {"not_before": starts, "expires_at": ends}, "revoked_at": revoked, "first_hold": first_hold, "expect": expect}
    good = {"accepted": True}
    write("buyer-keys", "The seller checks the working key of the caller on 9 January 2027 or later. first_hold is recorded_at of the first revision of the hold.", [
        case("key-is-current", good, on("01-05")), case("key-ended-after-the-money-was-set-aside", good, on("01-05"), ends=on("01-06")), case("key-was-revoked-after-the-money-was-set-aside", good, on("01-05"), revoked=on("01-06")),
        case("key-had-ended-before", NOT_NOW, on("01-05"), ends=on("01-05")), case("key-was-not-valid-yet", NOT_NOW, on("01-05"), starts=on("01-06")), case("key-was-revoked-before", NOT_YOU, on("01-05"), revoked=on("01-04")),
    ])


PAID, BACK = ("final", "met", "all"), ("final", "not-met", "nothing")


def hold_view(state, parts, said):
    """The view of a hold. parts maps each slice to its amount and deadline. said maps a slice to its state, its result, and its date or the amount that was released. Any other slice waits."""
    rows = []
    for slice_id, (total, last) in parts.items():
        now, result, more = said.get(slice_id, ("waiting", None, last))
        released = {"all": total, "nothing": 0}.get(more) if now == "final" else None
        released = int(more) if now == "final" and released is None else released
        rows.append([slice_id, now, result, None, "0", str(released), str(total - released)] if now == "final" else [slice_id, now, result, on(more), str(total), "0", "0"])
    return {"state": state, "slices": rows}


def step(what, at, expect, **more):
    return {"do": what, "at": on(at), **more, "expect": expect}


# One step each. The names of the members are those of the records.
def tick(at, expect): return step("tick", at, expect)
def confirm(at, expect): return step("confirm", at, expect)
def pause(begins, at, expect): return step("pause", at, expect, begins=on(begins))
def event(slice_id, by, result, at, expect, **more): return step("event", at, expect, slice_id=slice_id, issuer=by, result=result, **more)
def dispute(at, expect, *names, by="buyer", case="case-1"): return step("dispute", at, expect, dispute_id=case, issuer=by, slice_ids=list(names))
def answer(at, expect, by, case="case-1", digest="answer"): return step("answer", at, expect, dispute_id=case, issuer=by, digest=f"{digest} of {by}")
def owes(who, amount, to="buyer"): return {"from": who, "to": to, "amount": amount}


def award(at, expect, *rows, by="arbiter", case="case-1", owed=()):
    return step("decide", at, expect, dispute_id=case, issuer=by, owed=list(owed), awards=[{"slice_id": s, "to_payee": p, "to_caller": c, "met": m} for s, p, c, m in rows])


def settle(at, expect, slice_id, to_payee, to_caller, *signers, deadline=None, **more):
    return step("settle", at, expect, signers=list(signers), slice_id=slice_id, to_payee=to_payee, to_caller=to_caller, deadline=deadline, **more)


def holds():
    parts = {"carriage": (16000, "02-10"), "design": (7000, "02-01"), "making": (115000, "02-01")}
    state = lambda kind, **said: hold_view(kind, parts, said)
    now = lambda **said: state("confirmed", **said)
    wait = lambda date: ("waiting", None, date)
    moved = lambda first, last, **said: now(**{"design": wait(first), "carriage": wait(last), **said})
    stated = lambda result, date: ("stated", result, date)
    stopped = lambda date, **said: now(**{**dict.fromkeys(parts, ("stopped", None, date)), **said})
    none = dict.fromkeys(parts, BACK)
    begin = confirm("01-04T11:59:59", now())
    extend = lambda at, expect, slice_id, deadline, *signers: settle(at, expect, slice_id, None, None, *signers, deadline=on(deadline))
    run = lambda i, rules, *steps, order=None, start=begin: {"id": i, "requirements": ["TRD-" + r for r in rules.split()], "order": order or table(), "steps": [start, *steps] if not rules.startswith("011") else list(steps)}
    linked = table(slices=[dict(s, depends_on=["making"]) if s["slice_id"] != "making" else s for s in table()["slices"]])
    chain = table(slices=[dict(s, depends_on={"carriage": ["design"], "design": ["making"], "making": []}[s["slice_id"]]) for s in table()["slices"]])
    joined = table(slices=[dict(s, depends_on=["design", "making"]) if s["slice_id"] == "carriage" else s for s in table()["slices"]])
    late = ("stopped", None, "01-27")
    slow, wary = dict(linked, object_within_seconds=172800), table(object_within_seconds=172800)
    everyone = lambda at, expect, *who: [answer(at, expect, by) for by in who]
    all_paid = state("finished", carriage=PAID, design=PAID, making=PAID)
    delivered = lambda key, expect: event("carriage", "buyer", "met", "01-20", expect, delegation=key)
    release = lambda key, expect, amount="115000", rest="0", *others: settle("01-20", expect, "making", amount, rest, "buyer", *others, delegations={"buyer": key})
    only_carriage = now(carriage=("stopped", None, "02-02"))
    making_stopped = now(making=("stopped", None, "01-27"))
    one_maker = table(slices=[dict(s, payee="maker") if s["slice_id"] == "design" else s for s in table()["slices"]])
    by_agreement = lambda **said: stopped("01-27", design=PAID, **said)
    write("holds", "Messages in the order in which one record keeper decides them. Each row of slices holds the members of a slice in the order of the record: slice_id, state, result, until, held, released, returned.", [
        run("every-part-arrives", "010 014", event("design", "maker", "met", "01-20", now(design=PAID)), event("making", "carrier", "met", "01-25", now(design=PAID, making=PAID)), event("carriage", "buyer", "met", "01-27", all_paid)),
        run("seller-never-answers", "011 012", tick("01-04T11:59:59", state("reserved")), tick("01-04T12", state("lapsed", **none)), confirm("01-04T12:00:01", state("lapsed", **none))),
        run("buyer-closes-first", "011", step("close", "01-04T10", state("closed", **none)), confirm("01-04T10:00:01", state("closed", **none))),
        run("seller-confirms-first", "011", begin, step("close", "01-04T11:59:59", now())),
        run("everyone-in-the-order-can-ask", "010", *(step("ask", "01-05", now(), issuer=who) for who in ("buyer", "maker", "designer", "carrier", "arbiter")), step("ask", "01-05", refused("OPERATION_NOT_FOUND"), issuer="stranger")),
        run("somebody-who-only-states-an-event-can-ask", "010", step("ask", "01-05", now(), issuer="workshop"), order=table(slices=[dict(s, event_by="workshop") if s["slice_id"] == "design" else s for s in table()["slices"]])),
        run("deadline-rules", "014", tick("02-01", now(design=PAID, making=BACK)), tick("02-10", state("finished", carriage=PAID, design=PAID, making=BACK))),
        run("event-at-the-deadline-is-late", "014", event("making", "carrier", "met", "02-01", now(design=PAID, making=BACK))),
        run("event-from-the-wrong-person", "014", event("making", "maker", "met", "01-20", NOT_YOU)),
        run("not-met-returns", "014", event("making", "carrier", "not-met", "01-20", now(making=BACK))),
        run("only-the-first-event-counts", "014", event("design", "maker", "met", "01-20", now(design=stated("met", "01-22"))), event("design", "maker", "not-met", "01-20T01", now(design=stated("met", "01-22"))),
            tick("01-22", now(design=PAID)), order=wary),
        run("met-and-not-met-look-different", "010 014", event("design", "maker", "met", "01-20", now(design=stated("met", "01-22"))), event("making", "carrier", "not-met", "01-21", now(design=stated("met", "01-22"), making=stated("not-met", "01-23"))),
            tick("01-23", now(design=PAID, making=BACK)), order=wary),
        run("waits-for-the-slice-it-depends-on", "014", event("design", "maker", "met", "01-20", now(design=stated("met", "01-20"))), event("making", "carrier", "met", "01-21", now(design=PAID, making=PAID)), order=linked),
        run("silence-waits-for-the-slice-it-depends-on", "010 014", tick("02-01", now(design=stated("met", "02-01"), making=wait("03-01"))), event("making", "carrier", "met", "02-15", all_paid),
            start=confirm("01-04T11:59:59", now(making=wait("03-01"))), order=dict(linked, slices=[dict(s, deadline=on("03-01")) if s["slice_id"] == "making" else s for s in linked["slices"]])),
        run("failed-dependency-returns-the-rest", "014", event("making", "carrier", "not-met", "01-20", state("finished", **none)), order=linked),
        run("nobody-objects", "014", event("making", "carrier", "not-met", "01-20", now(making=stated("not-met", "01-22"))), tick("01-21T23:59:59", now(making=stated("not-met", "01-22"))), tick("01-22", state("finished", **none)), order=slow),
        run("event-before-confirmation", "011", event("design", "maker", "met", "01-02", NOT_NOW), dispute("01-02", NOT_NOW, "design"), begin),

        # TRD-014: the caller states an event that pays out its own money
        run("buyer-releases-with-a-working-key", "014", delivered(working_key("serve spend", 16000), now(carriage=PAID))),
        run("buyer-key-below-the-amount", "014", delivered(working_key("serve spend", 15999), NOT_YOU)), run("buyer-key-without-spend", "014", delivered(working_key("serve", 16000), NOT_YOU)),
        run("buyer-key-without-serve", "014", delivered(working_key("spend", 16000), NOT_YOU)), run("buyer-key-without-an-entry", "014", delivered(working_key("serve spend", 0), NOT_YOU)),
        run("buyer-key-for-another-asset", "014", delivered(working_key("serve spend", 16000, asset="fiat:USD"), NOT_YOU)), run("buyer-key-for-another-record-keeper", "014", delivered(working_key("serve spend", 16000, keeper="bank"), NOT_YOU)),
        run("buyer-key-that-only-reports-a-failure", "014", event("carriage", "buyer", "not-met", "01-20", now(carriage=BACK), delegation=working_key("serve", 0))),
        run("working-key-of-somebody-else", "014", event("making", "carrier", "met", "01-20", now(making=PAID), delegation=working_key("serve", 0))),

        # TRD-015, TRD-016 and TRD-044: disputes
        run("time-to-object", "014 015 044", event("making", "carrier", "not-met", "01-20", now(making=stated("not-met", "01-22"))),
            dispute("01-21T23:59:59", stopped("01-28T23:59:59", making=("stopped", "not-met", "01-28T23:59:59")), "making", by="maker"),
            award("01-25T11:59:58", NOT_NOW, ("making", "115000", "0", True)), award("01-25T11:59:59", moved("02-04T12", "02-13T12", making=PAID), ("making", "115000", "0", True)), order=slow),
        run("damage-in-transit-stops-one-slice", "015 016", dispute("01-26", only_carriage, "carriage"), event("design", "maker", "met", "01-26T01", now(carriage=("stopped", None, "02-02"), design=PAID)),
            event("making", "carrier", "met", "01-26T02", now(carriage=("stopped", None, "02-02"), design=PAID, making=PAID)), *everyone("01-27", now(carriage=("stopped", None, "02-02"), design=PAID, making=PAID), "maker", "carrier"),
            award("01-28", state("finished", carriage=("final", "met", "4000"), design=PAID, making=PAID), ("carriage", "4000", "12000", True))),
        run("dispute-stops-dependent-slices", "015", dispute("01-20", stopped("01-27"), "making"), order=linked),
        run("decision-after-every-answer", "044", dispute("01-20", stopped("01-27"), "making"), *everyone("01-21", stopped("01-27"), "maker", "designer"), award("01-22", NOT_NOW, ("making", "115000", "0", True)),
            answer("01-22", stopped("01-27"), "carrier"), award("01-22", moved("02-03", "02-12", making=PAID), ("making", "115000", "0", True)), order=linked),
        run("decision-after-half-of-the-time", "044", dispute("01-20", making_stopped, "making"), award("01-23T11:59:59", NOT_NOW, ("making", "115000", "0", True)), award("01-23T12", now(making=PAID), ("making", "115000", "0", True))),
        run("half-of-an-odd-number-of-seconds", "044", dispute("01-20", now(making=("stopped", None, "01-20T00:00:05")), "making"), award("01-20T00:00:02", NOT_NOW, ("making", "115000", "0", True)),
            award("01-20T00:00:03", now(making=PAID), ("making", "115000", "0", True)), order=table(decide_within_seconds=5)),
        run("who-is-heard", "044", dispute("01-20", making_stopped, "making"), *(answer("01-20T01", NOT_YOU, by) for by in ("buyer", "carrier", "arbiter", "stranger")), answer("01-20T01", making_stopped, "maker"),
            award("01-20T02", now(making=PAID), ("making", "115000", "0", True))),
        run("event-during-a-stop-applies-afterwards", "015", dispute("01-20", stopped("01-27"), "making"), event("carriage", "buyer", "not-met", "01-21", stopped("01-27", carriage=("stopped", "not-met", "01-27"))),
            *everyone("01-21T01", stopped("01-27", carriage=("stopped", "not-met", "01-27")), "maker", "designer", "carrier"), award("01-22", moved("02-03", "01-24", making=PAID, carriage=stated("not-met", "01-24")), ("making", "115000", "0", True)),
            tick("01-23T23:59:59", moved("02-03", "01-24", making=PAID, carriage=stated("not-met", "01-24"))), tick("01-24", moved("02-03", "01-24", making=PAID, carriage=BACK)), order=slow),
        run("a-stop-moves-the-deadline", "015", dispute("01-30", stopped("02-06"), "making"), award("02-04", moved("02-06", "02-15", making=PAID), ("making", "115000", "0", True)),
            tick("02-05T23:59:59", moved("02-06", "02-15", making=PAID)), tick("02-06", moved("02-06", "02-15", making=PAID, design=PAID)), order=linked),
        run("time-for-objections-also-stops", "015", event("design", "maker", "met", "01-20", now(design=stated("met", "01-22"))), dispute("01-21", stopped("01-28", design=("stopped", "met", "01-28")), "making"),
            award("01-25", moved("02-01", "02-14", making=PAID, design=stated("met", "01-26")), ("making", "115000", "0", True)), tick("01-25T23:59:59", moved("02-01", "02-14", making=PAID, design=stated("met", "01-26"))),
            tick("01-26", moved("02-01", "02-14", making=PAID, design=PAID)), order=slow),
        run("arbiter-stays-silent", "016", dispute("01-20", making_stopped, "making"), tick("01-26T23:59:59", making_stopped), tick("01-27", now(making=BACK))),
        run("undecided-and-late-tick-give-the-same", "016", dispute("01-28", stopped("02-04"), "making"), tick("02-08", moved("02-08", "02-17", making=PAID, design=PAID)), tick("02-17", all_paid), order=dict(linked, if_undecided="payee")),
        run("part-of-the-money-but-not-met", "016", dispute("01-20", stopped("01-27"), "making"), award("01-24", state("finished", making=("final", "not-met", "20000"), design=BACK, carriage=BACK), ("making", "20000", "95000", False)), order=linked),
        run("nothing-for-the-maker-but-the-others-go-on", "016", dispute("01-20", stopped("01-27"), "making"), award("01-24", moved("02-05", "02-14", making=("final", "met", "0")), ("making", "0", "115000", True)), order=linked),
        run("two-disputes-stop-one-slice", "010 015", dispute("01-20", now(design=late, carriage=late), "design"), dispute("01-21", now(design=late, making=("stopped", None, "01-28"), carriage=("stopped", None, "01-28")), "making", case="case-2"), order=joined),
        run("the-dispute-that-names-a-slice-sets-its-date", "010 015", dispute("01-20", now(carriage=late), "carriage"), dispute("01-21", now(carriage=late, design=("stopped", None, "01-28"), making=("stopped", None, "01-28")), "making", case="case-2"), order=linked),
        run("time-for-objections-that-had-ended-does-not-move", "015", event("carriage", "buyer", "met", "01-20", now(carriage=stated("met", "01-20"))),
            dispute("01-21", now(design=("stopped", None, "01-28"), carriage=("stopped", "met", "01-28")), "design"), award("01-24T12", now(design=PAID, carriage=stated("met", "01-20")), ("design", "7000", "0", True)), order=joined),
        run("a-stopped-slice-does-not-return", "014 015", dispute("01-20", now(design=late, carriage=late), "design"), event("making", "carrier", "not-met", "01-21", now(making=BACK, design=late, carriage=late)), tick("01-22", now(making=BACK, design=late, carriage=late)),
            award("01-24", state("finished", making=BACK, design=PAID, carriage=BACK), ("design", "7000", "0", True)), order=joined),
        run("a-stop-passes-through-a-final-slice", "015 038", settle("01-10", now(design=PAID), "design", "7000", "0", "buyer"), dispute("01-20", by_agreement(), "making"),
            event("carriage", "buyer", "met", "01-21", by_agreement(carriage=("stopped", "met", "01-27"))), award("01-24", state("finished", design=PAID, making=BACK, carriage=PAID), ("making", "0", "115000", False)), order=chain),
        run("a-stop-ends-when-the-slice-above-is-settled", "015 016 038", dispute("01-20", stopped("01-27"), "design", "making"), settle("01-22", now(design=PAID, making=("stopped", None, "01-27"), carriage=wait("02-12")), "design", "7000", "0", "buyer"),
            tick("01-27", now(design=PAID, making=BACK, carriage=wait("02-12"))), order=table(slices=[dict(s, depends_on=["design"]) if s["slice_id"] == "carriage" else s for s in table()["slices"]])),
        run("an-answer-counts-once", "044", dispute("01-20", stopped("01-27"), "making"), answer("01-20T01", stopped("01-27"), "maker"), answer("01-20T02", stopped("01-27"), "maker"), answer("01-20T03", NOT_NOW, "maker", digest="other answer"),
            award("01-23T12", moved("02-04T12", "02-13T12", making=PAID), ("making", "115000", "0", True)), answer("01-23T13", moved("02-04T12", "02-13T12", making=PAID), "maker"), answer("01-23T14", NOT_NOW, "designer"), order=linked),
        run("dependent-slice-in-its-own-dispute", "015 016", dispute("01-20", stopped("01-27"), "making"), dispute("01-21", stopped("01-27", carriage=("stopped", None, "01-28")), "carriage", by="carrier", case="case-2"),
            award("01-24", now(making=BACK, design=BACK, carriage=("stopped", None, "01-28")), ("making", "0", "115000", False)), award("01-25", state("finished", making=BACK, design=BACK, carriage=PAID), ("carriage", "16000", "0", True), case="case-2"), order=linked),
        run("one-dispute-for-each-slice", "015", dispute("01-20", making_stopped, "making"), dispute("01-20T01", NOT_NOW, "making", by="maker", case="case-2")),
        run("stranger-cannot-dispute", "015", dispute("01-20", NOT_YOU, "making", by="stranger")),
        run("no-arbiter-no-dispute", "015", dispute("01-20", NOT_YOU, "making"), order=table(arbiter=None)),
        run("payee-cannot-decide", "016", dispute("01-20", making_stopped, "making"), award("01-24", NOT_YOU, ("making", "115000", "0", True), by="maker")),
        run("award-does-not-add-up", "016", dispute("01-20", making_stopped, "making"), award("01-24", WRONG, ("making", "115000", "1", True))),
        run("a-payee-owes-back-what-it-received", "017", event("design", "maker", "met", "01-20", now(design=PAID)), dispute("01-21", now(design=PAID, making=("stopped", None, "01-28")), "making"),
            *(award("01-25", WRONG, ("making", "0", "115000", False), owed=[debt]) for debt in (owes("designer", "7001"), owes("designer", "7000", "stranger"), owes("maker", "1"))),
            award("01-25", now(design=PAID, making=BACK), ("making", "0", "115000", False), owed=[owes("designer", "7000")])),
        run("an-award-is-not-owed-back-in-the-same-decision", "017", event("design", "maker", "met", "01-20", now(design=PAID)), dispute("01-21", now(design=PAID, making=("stopped", None, "01-28")), "making"),
            award("01-25", WRONG, ("making", "3000", "112000", True), owed=[owes("maker", "7001")]), award("01-25", now(design=PAID, making=("final", "met", "3000")), ("making", "3000", "112000", True), owed=[owes("maker", "7000")]), order=one_maker),

        # TRD-038: settlements
        run("caller-releases-early", "038", settle("01-06", now(making=PAID), "making", "115000", "0", "buyer")),
        run("caller-releases-with-a-working-key", "038", release(working_key("spend", 115000), now(making=PAID))), run("caller-key-below-the-released-amount", "038", release(working_key("spend", 114999), NOT_YOU)),
        run("caller-key-counts-only-what-is-released", "038", release(working_key("spend", 15000), now(making=("final", "met", "15000")), "15000", "100000", "maker")),
        run("caller-key-without-spend", "038", release(working_key("serve", 115000), NOT_YOU)),
        run("caller-cannot-take-back-alone", "038", settle("01-06", NOT_YOU, "making", "0", "115000", "buyer")),
        run("payee-gives-up", "038", settle("01-06", now(making=stated("not-met", "01-08")), "making", "0", "115000", "maker"), tick("01-08", state("finished", **none)), order=slow),
        run("payee-gives-back-after-its-part-was-done", "038", event("making", "carrier", "met", "01-20", now(making=stated("met", "01-22"))), settle("01-20T01", now(making=("final", "met", "0")), "making", "0", "115000", "maker"),
            event("carriage", "buyer", "met", "01-21", now(making=("final", "met", "0"), carriage=stated("met", "01-23"))), tick("01-23", now(making=("final", "met", "0"), carriage=PAID)), order=slow),
        run("both-divide-a-disputed-slice", "038", dispute("01-20", stopped("01-27"), "making"), settle("01-21", moved("02-02", "02-11", making=("final", "met", "100000")), "making", "100000", "15000", "buyer", "maker"),
            award("01-24", NOT_NOW, ("making", "0", "115000", False)), order=linked),
        run("payee-cannot-end-a-dispute-alone", "038", dispute("01-20", stopped("01-27"), "making"), settle("01-21", NOT_YOU, "making", "0", "115000", "maker"), order=linked),
        run("later-deadline-needs-everyone-who-depends-on-it", "038", extend("01-20", NOT_YOU, "making", "03-01", "buyer", "maker"), extend("01-20", moved("03-01", "03-10", making=wait("03-01")), "making", "03-01", "buyer", "maker", "designer", "carrier"),
            tick("02-10", moved("03-01", "03-10", making=wait("03-01"))), tick("03-01", state("finished", **none)), order=linked),
        run("later-deadline-gives-later-work-its-time", "038", extend("01-25", moved("02-20", "03-01", making=wait("02-20")), "making", "02-20", "buyer", "maker", "designer", "carrier"),
            event("making", "carrier", "met", "02-19", moved("02-20", "03-01", making=PAID)), event("carriage", "buyer", "not-met", "02-25", state("finished", making=PAID, design=PAID, carriage=BACK)), order=linked),
        run("later-deadline-reaches-through-others", "038", extend("01-20", NOT_YOU, "making", "02-03", "buyer", "maker", "designer"), extend("01-20", moved("02-03", "02-12", making=wait("02-03")), "making", "02-03", "buyer", "maker", "designer", "carrier"), order=chain),
        run("later-deadline-moves-only-what-still-waits", "038", event("design", "maker", "met", "01-20", now(design=stated("met", "01-22"))),
            extend("01-21", now(design=stated("met", "01-22"), making=wait("02-03"), carriage=wait("02-12")), "making", "02-03", "buyer", "maker", "designer", "carrier"), order=slow),
        run("later-deadline-leaves-a-stopped-slice-alone", "015 038", dispute("01-20", now(design=late, carriage=late), "design"), extend("01-21", now(design=late, carriage=late, making=wait("02-05")), "making", "02-05", "buyer", "maker", "carrier"),
            award("01-24", now(design=PAID, carriage=wait("02-14"), making=wait("02-05")), ("design", "7000", "0", True)), order=joined),
        run("a-deadline-never-moves-back", "038", extend("01-20", NOT_NOW, "making", "01-31", "buyer", "maker")),
        run("no-later-deadline-after-the-event", "038", event("making", "carrier", "met", "01-20", now(making=stated("met", "01-22"))), extend("01-21", NOT_NOW, "making", "02-05", "buyer", "maker"), order=wary),
        run("settlement-does-not-add-up", "038", settle("01-06", WRONG, "making", "115001", "0", "buyer", "maker")),
        run("a-final-slice-stays-final", "038", event("design", "maker", "met", "01-20", now(design=PAID)), settle("01-21", NOT_NOW, "design", "0", "7000", "buyer", "designer")),

        # WIR-057: the record keeper could not receive messages
        run("pause-moves-the-deadlines", "014", pause("01-31T12", "02-02", moved("02-02T13", "02-11T13", making=wait("02-02T13"))), event("making", "carrier", "met", "02-02T12:59:59", moved("02-02T13", "02-11T13", making=PAID)),
            tick("02-02T13", moved("02-02T13", "02-11T13", making=PAID, design=PAID))),
        run("pause-of-300-seconds-moves-nothing", "014", pause("01-31T23:57", "02-01T00:02", now(design=PAID, making=BACK))),
        run("pause-of-301-seconds-moves-the-deadlines", "014", pause("01-31T23:56:59", "02-01T00:02", moved("02-01T01:05:01", "02-10T01:05:01", making=wait("02-01T01:05:01")))),
        run("deadline-that-had-passed-does-not-come-back", "014", pause("02-01", "02-02", moved("02-01", "02-11T01", design=PAID, making=BACK))),
        run("two-pauses-add-up", "014", pause("01-10", "01-11", moved("02-02T01", "02-11T01", making=wait("02-02T01"))), pause("02-01", "02-01T12", moved("02-02T14", "02-11T14", making=wait("02-02T14")))),
        run("pause-moves-the-time-for-objections", "014", event("making", "carrier", "not-met", "01-20", now(making=stated("not-met", "01-22"))), pause("01-21", "01-23", moved("02-03T01", "02-12T01", making=stated("not-met", "01-24T01"))),
            dispute("01-24T00:59:59", now(making=("stopped", "not-met", "01-31T00:59:59"), design=wait("02-03T01"), carriage=wait("02-12T01")), "making", by="maker"), order=wary),
        run("pause-moves-the-time-of-the-arbiter", "014 016", dispute("01-20", stopped("01-27"), "making"), pause("01-26", "01-28", stopped("01-29T01")), tick("01-29T00:59:59", stopped("01-29T01")), tick("01-29T01", state("finished", **none)), order=linked),
        run("pause-moves-the-half-of-the-time-too", "014 044", dispute("01-20", stopped("01-27"), "making"), pause("01-22", "01-24", stopped("01-29T01")), award("01-25T12:59:59", NOT_NOW, ("making", "115000", "0", True)),
            award("01-25T13", moved("02-06T13", "02-15T13", making=PAID), ("making", "115000", "0", True)), order=linked),
        run("pause-inside-a-stop-counts-once", "014 015", dispute("01-20", stopped("01-27"), "making"), pause("01-22", "01-24", stopped("01-29T01")), award("01-26", moved("02-07", "02-16", making=PAID), ("making", "115000", "0", True)),
            tick("02-07", moved("02-07", "02-16", making=PAID, design=PAID)), event("carriage", "buyer", "not-met", "02-16", all_paid), order=linked),
        run("pause-after-a-dispute-that-nobody-decided", "014 016", dispute("01-20", stopped("01-27"), "making"), pause("01-28", "01-30", moved("02-10T01", "02-19T01", making=PAID)), order=dict(linked, if_undecided="payee")),
        run("pause-does-not-move-the-confirmation", "011 014", pause("01-04T11", "01-04T13", state("lapsed", **none))),
        run("pause-before-the-confirmation", "011 014", pause("01-02", "01-03", state("reserved", design=wait("02-02T01"), making=wait("02-02T01"), carriage=wait("02-11T01"))),
            confirm("01-04T11:59:59", moved("02-02T01", "02-11T01", making=wait("02-02T01")))),
        run("pause-after-a-moved-deadline", "014 038", extend("01-20", moved("02-10", "02-19", making=wait("02-10")), "making", "02-10", "buyer", "maker", "designer", "carrier"),
            pause("02-09", "02-12", moved("02-13T01", "02-22T01", making=wait("02-13T01"))), event("making", "carrier", "met", "02-12T12", moved("02-13T01", "02-22T01", making=PAID)), order=linked),
    ])
    rows = lambda making, carriage: [dict(zip(("slice_id", "state", "result", "until", "held", "released", "returned"), row)) for row in hold_view("confirmed", {"carriage": (2000, "02-10"), "making": (20000, "02-01")}, {"making": making, "carriage": carriage})["slices"]]
    waits, half = ("waiting", None, "02-10"), ("final", "met", "12000")
    case = lambda i, making, carriage, charged, still, returned, *refunds: {"id": i, "requirements": ["TRD-010", "TRD-042"], "slices": rows(making, carriage), "refunds": list(refunds), "expect": {"charged": charged, "still_chargeable": still, "returned": returned}}
    write("order-receipts", "A chair for 20000 and its carriage for 2000. slices are those of one revision of the hold, and refunds are the payments that were booked for the receipt so far. The result holds the amounts of the receipt that goes with this revision.", [
        case("nothing-has-moved", ("waiting", None, "02-01"), waits, "0", "22000", "0"), case("one-part-is-paid", PAID, waits, "20000", "2000", "0"), case("the-maker-pays-something-back", PAID, waits, "20000", "2000", "10000", "10000"),
        case("the-next-part-is-paid-after-a-refund", PAID, PAID, "22000", "0", "10000", "10000"), case("two-refunds", PAID, PAID, "22000", "0", "10500", "10000", "500"),
        case("money-that-comes-back-from-the-hold-was-never-charged", PAID, BACK, "20000", "0", "0"), case("a-slice-that-was-divided", half, BACK, "12000", "0", "0"), case("nothing-was-paid", BACK, BACK, "0", "0", "0"),
    ])


def trials():
    part = lambda slice_id, amount, what, deadline, silent: {"slice_id": slice_id, "payee": "newcomer", "role": "provider", "amount": amount, "event": what, "event_by": "evaluator", "deadline": on(deadline), "if_silent": silent, "depends_on": []}
    euro = lambda amount: {"asset_id": "fiat:EUR", "exponent": 2, "amount": amount}
    first, second = part("pay-on-fail", "8000", "delivered", "02-01", "release"), part("pay-rest", "12000", "approved", "02-03", "return")
    job = lambda one=first, two=second, **more: table(**{"order_id": "job-1", "issuer": "newcomer", "price": euro("20000"), "object_within_seconds": 172800, "if_undecided": "payee", "slices": [one, two], **more})
    trial = {"trial_id": "trial-1", "worker": "newcomer", "caller": "buyer", "underwriter": "fund", "evaluator": "evaluator", "max_loss": euro("20000"), "worker_pay_on_fail": euro("8000"), "worker_owes_on_fail": euro("3000")}
    parts = {"pay-on-fail": (8000, "02-01"), "pay-rest": (12000, "02-03")}

    def view(state, cover, sure=None, rest=None):
        said = {n: s for n, s in (("pay-on-fail", sure), ("pay-rest", rest)) if s}
        ended = {"fund": ("final", "not-met", "nothing"), "buyer": ("final", "met", "all")}
        return {"order": state and hold_view(state, parts, said), "cover": hold_view("finished" if cover in ended else "confirmed", {"all": (20000, cover)}, {"all": ended[cover]} if cover in ended else {})}

    now = lambda cover, sure=None, rest=None: view("confirmed", cover, sure, rest)
    stated = lambda result, date: ("stated", result, date)
    stopped = lambda result, date: ("stopped", result, date)
    placed = [tick("01-03", view(None, "01-04T12")), step("reserve", "01-03T12", view("reserved", "01-04T12"))]
    begun = [*placed, confirm("01-04", now("02-03"))]
    said = lambda result, date="01-10": event("pay-rest", "evaluator", result, date, now("01-12", rest=stated(result, "01-12")))
    case = lambda i, *steps, order=None, start=begun: {"id": i, "requirements": ["TRD-030"], "trial": trial, "order": order or job(), "signed_by": ["fund", "newcomer"], "steps": [*start, *steps]}
    form = lambda i, expect, order=None, signed_by=("fund", "newcomer"), **changes: {"id": i, "requirements": ["TRD-030"], "trial": {**trial, **changes}, "order": order or job(), "signed_by": list(signed_by), "expect": expect}
    unsigned = refused("SIGNATURE_INVALID")
    write("trials", "The work order of a trial and the hold of its cover at the same record keeper. order is null until the money of the work order is set aside. The slice of the cover is called all here. A cover that is released goes to the caller, and one that returns goes to the underwriter.", [
        case("passed", event("pay-on-fail", "evaluator", "met", "01-09", now("02-03", stated("met", "01-11"))), event("pay-rest", "evaluator", "met", "01-10", now("01-12", stated("met", "01-11"), stated("met", "01-12"))),
             tick("01-11", now("01-12", PAID, stated("met", "01-12"))), tick("01-12", view("finished", "fund", PAID, PAID))),
        case("failed", event("pay-on-fail", "evaluator", "met", "01-09", now("02-03", stated("met", "01-11"))), event("pay-rest", "evaluator", "not-met", "01-10", now("01-12", stated("met", "01-11"), stated("not-met", "01-12"))),
             tick("01-12", view("finished", "buyer", PAID, BACK))),
        case("evaluator-says-nothing", tick("02-01", now("02-03", PAID)), tick("02-03", view("finished", "fund", PAID, BACK))),
        case("evaluator-has-no-result", event("pay-on-fail", "evaluator", "met", "01-09", now("02-03", stated("met", "01-11"))), tick("02-02", now("02-03", PAID)), tick("02-03", view("finished", "fund", PAID, BACK))),
        case("buyer-lies-about-the-delivery", event("pay-on-fail", "buyer", "not-met", "01-09", NOT_YOU), tick("02-01", now("02-03", PAID))),
        case("arbiter-finds-that-it-failed", said("met"), dispute("01-11", now("01-18", rest=stopped("met", "01-18")), "pay-rest"), answer("01-12", now("01-18", rest=stopped("met", "01-18")), "newcomer"),
             award("01-13", now("buyer", rest=BACK), ("pay-rest", "0", "12000", False)), tick("02-01", view("finished", "buyer", PAID, BACK))),
        case("arbiter-finds-that-it-passed", said("not-met"), dispute("01-11", now("01-18", rest=stopped("not-met", "01-18")), "pay-rest", by="newcomer"), answer("01-12", now("01-18", rest=stopped("not-met", "01-18")), "buyer"),
             award("01-13", now("fund", rest=PAID), ("pay-rest", "12000", "0", True))),
        case("arbiter-divides-and-it-still-failed", said("not-met"), dispute("01-11", now("01-18", rest=stopped("not-met", "01-18")), "pay-rest", by="newcomer"), award("01-15", now("buyer", rest=("final", "not-met", "2000")), ("pay-rest", "2000", "10000", False))),
        case("nobody-decides-the-dispute", said("not-met"), dispute("01-11", now("01-18", rest=stopped("not-met", "01-18")), "pay-rest", by="newcomer"), tick("01-18", now("fund", rest=PAID))),
        case("buyer-disputes-everything-and-nobody-decides", dispute("01-05", now("01-12", stopped(None, "01-12"), stopped(None, "01-12")), "pay-on-fail", "pay-rest"), tick("01-12", view("finished", "fund", PAID, PAID))),
        case("buyer-releases-the-rest", settle("01-10", now("fund", rest=PAID), "pay-rest", "12000", "0", "buyer")),
        case("newcomer-gives-the-rest-back", settle("01-10", now("01-12", rest=stated("not-met", "01-12")), "pay-rest", "0", "12000", "newcomer"), tick("01-12", now("fund", rest=BACK))),
        case("both-divide-the-rest", settle("01-10", now("fund", rest=("final", "met", "5000")), "pay-rest", "5000", "7000", "buyer", "newcomer")),
        case("seller-never-confirms", tick("01-04T12", view("lapsed", "fund", BACK, BACK)), start=placed), case("buyer-closes-first", step("close", "01-03T13", view("closed", "fund", BACK, BACK)), start=placed),
        case("buyer-never-accepts", tick("01-04T11:59:59", view(None, "01-04T12")), tick("01-04T12", view(None, "fund")), start=placed[:1]),
        case("pause-moves-the-cover-too", pause("01-31", "02-02", now("02-05T01", ("waiting", None, "02-03T01"), ("waiting", None, "02-05T01"))), tick("02-05T01", view("finished", "fund", PAID, BACK))),
        form("trial-and-order-fit", {"accepted": True}), form("sure-pay-equals-the-cover", {"accepted": True}, max_loss=euro("8000")), form("sure-pay-above-the-cover", WRONG, max_loss=euro("7999")),
        form("worker-owes-more-than-its-sure-pay", WRONG, worker_owes_on_fail=euro("8001")), form("sure-pay-differs-from-the-slice", WRONG, worker_pay_on_fail=euro("7000")), form("another-buyer", WRONG, caller="stranger"),
        *(form("evaluator-is-the-" + who, WRONG, job(dict(first, event_by=name_), dict(second, event_by=name_)), evaluator=name_) for who, name_ in (("worker", "newcomer"), ("caller", "buyer"), ("underwriter", "fund"))),
        form("buyer-states-the-delivery", WRONG, job(dict(first, event_by="buyer"))), form("silence-takes-the-sure-pay", WRONG, job(dict(first, if_silent="return"))), form("silence-pays-the-rest", WRONG, job(two=dict(second, if_silent="release"))),
        *(form("arbiter-is-the-" + who, WRONG, job(arbiter=name_)) for who, name_ in (("worker", "newcomer"), ("caller", "buyer"), ("underwriter", "fund"), ("evaluator", "evaluator"))), form("no-arbiter", WRONG, job(arbiter=None)),
        form("silent-arbiter-gives-the-money-back", WRONG, job(if_undecided="caller")), form("less-than-two-days-to-object", WRONG, job(object_within_seconds=172799)),
        form("rest-depends-on-the-sure-pay", WRONG, job(two=dict(second, depends_on=["pay-on-fail"]))), form("sure-pay-depends-on-the-rest", WRONG, job(dict(first, depends_on=["pay-rest"]))),
        form("underwriter-did-not-sign", unsigned, signed_by=["newcomer"]), form("worker-did-not-sign", unsigned, signed_by=["fund"]), form("somebody-else-signed-too", unsigned, signed_by=["evaluator", "fund", "newcomer"]),
    ])


    digest = name("trial")

    def cover(i, expect, held="20000", **changes):
        hold = {"issuer": "keeper", "caller": "fund", "subject": digest, "acceptance_digest": None, "revision": "1", "state": "confirmed", "slices": [
            {"slice_id": "all", "state": "waiting", "result": None, "until": on("01-04T12"), "held": held, "released": "0", "returned": "0"}], **changes}
        return {"id": i, "requirements": ["TRD-010", "TRD-030"], "trial_digest": digest, "trial": trial, "order": job(), "hold": hold, "expect": expect}

    write("covers", "The hold that the buyer sees before it accepts the work order of a trial.", [
        cover("cover-is-there", {"accepted": True}), cover("cover-is-too-small", WRONG, "19999"), cover("cover-of-another-trial", WRONG, subject=name("trial 2")), cover("cover-at-another-record-keeper", WRONG, issuer="bank"),
    ])


def accounts():
    euro = {"asset_id": "fiat:EUR", "exponent": 2}
    start = {"record_keeper": "keeper", "asset": euro, "free": {"ana": "0", "ben": "100", "designer": "9000", "shop": "1000"},
             "receipts": {"receipt-1": {"revision": "1", "provider": "shop", "caller": "ana", "charged": "1000", "returned": "0"}}, "obligations": {"debt-1": {"debtor": "ben", "creditor": "ana", "open": "150"}},
             "decisions": {"decision-1": {"owed": [owes("designer", "7000")]}}}

    def view(result, free=None, returned=("1", "0"), debt="150", owed="7000", aside=None, purchases=None, presented=()):
        """What the record keeper holds after a step."""
        return {"result": result, "free": {k: str(v) for k, v in sorted({**start["free"], **(free or {})}.items())}, "receipts": {"receipt-1": {"returned": returned[1], "revision": returned[0]}},
                "open": {"debt-1": [["ben", "ana", debt]], "decision-1": [["designer", "buyer", owed]], "receipt-1": [["shop", "ana", str(1000 - int(returned[1]))]]}, "allowances": aside or {},
                "purchases": purchases or {}, "presented": list(presented)}

    def pay(at, expect, issuer, payee, cents, reason=None, number=1, label="", key=None, **changes):
        payment = {"digest": f"{issuer}-{number}{label}", "payment_id": f"payment-{number}", "issuer": issuer, "record_keeper": "keeper", "payee": payee, "amount": {**euro, "amount": str(cents)}, "for": reason, "expires_at": on("01-10"), **changes}
        return step("pay", at, expect, payment=payment, **({"delegation": key} if key else {}))

    case = lambda i, rule, *steps: {"id": i, "requirements": ["TRD-" + rule], **start, "steps": list(steps)}
    refund = lambda at, expect, cents, number=1, **more: pay(at, expect, "shop", "ana", cents, "receipt-1", number, **more)
    one = view("booked", {"shop": 700, "ana": 300}, ("2", "300"))
    poor = refused("FUNDS_NOT_AVAILABLE")
    key = lambda limit, total, purposes="spend": working_key(purposes, limit, total, delegation_id="key-1")

    def allow(at, expect, ceiling, signed_by=None, **changes):
        allowance = {"digest": "allowance-1", "issuer": "keeper", "owner": "shop", "ceiling": {**euro, "amount": str(ceiling)}, "present_by": on("01-20"), **changes}
        return step("allow", at, expect, allowance=allowance, signed_by={"shop": None} if signed_by is None else signed_by)

    aside = view("signed", {"shop": 400}, aside={"allowance-1": "600"})
    lasting = lambda limit, ends="01-20", purposes="spend", total=5000: {"shop": working_key(purposes, limit, total, delegation_id="key-1", expires_at=on(ends))}
    allowed = lambda i, *steps: case(i, "024", *steps)
    reserve = lambda at, expect: step("reserve", at, expect, acceptance={"digest": "acceptance-1", "caller": "shop", "provider": "ana", "price": {**euro, "amount": "300"}})
    present = lambda at, expect, pays="acceptance-1", payee="ana": step("present", at, expect, payment={"digest": "offline-1", "allowance_digest": "allowance-1", "payee": payee, "pays": pays})
    offline = lambda i, *steps: case(i, "026", allow("01-02", aside, 600), *steps)
    handed_in = lambda **more: view("presented", {"shop": 400}, aside={"allowance-1": "600"}, presented=["offline-1"], **more)
    both = {"free": {"shop": 100}, "aside": {"allowance-1": "600"}, "purchases": {"acceptance-1": "300"}}
    write("accounts", "Free money at one record keeper, and what its owners order. All amounts are in the one asset of the case. for names a receipt in any of its revisions, an obligation or a decision. "
          "receipts shows the newest revision, open shows who still can or must pay whom, allowances shows what is set aside for each allowance, purchases what is set aside for each acceptance, and presented lists the offline payments that arrived in time.", [
        case("refund-in-two-parts", "042", refund("01-03", one, 300), refund("01-04", view("booked", {"shop": 0, "ana": 1000}, ("3", "1000")), 700, 2)),
        case("refund-above-the-charge", "042", refund("01-03", WRONG, 1001)), case("second-refund-above-the-rest", "042", refund("01-03", one, 300), refund("01-04", WRONG, 701, 2)),
        case("refund-to-somebody-else", "042", pay("01-03", WRONG, "shop", "ben", 300, "receipt-1")), case("refund-by-somebody-else", "042", pay("01-03", NOT_YOU, "ben", "ana", 50, "receipt-1")),
        case("part-of-a-debt", "042", pay("01-03", view("booked", {"ben": 60, "ana": 40}, debt="110"), "ben", "ana", 40, "debt-1")),
        case("more-than-the-debt", "042", pay("01-03", WRONG, "ben", "ana", 151, "debt-1")), case("debt-paid-to-somebody-else", "042", pay("01-03", WRONG, "ben", "shop", 40, "debt-1")),
        case("what-a-decision-says", "042", pay("01-03", view("booked", {"designer": 2000, "buyer": 7000}, owed="0"), "designer", "buyer", 7000, "decision-1")),
        case("decision-about-another-person", "042", pay("01-03", NOT_YOU, "shop", "buyer", 700, "decision-1")), case("decision-names-another-payee", "042", pay("01-03", WRONG, "designer", "ana", 7000, "decision-1")),
        case("payment-for-nothing-named", "042", pay("01-03", view("booked", {"shop": 750, "ben": 350}), "shop", "ben", 250)),
        case("same-payment-twice", "042", refund("01-03", one, 300), refund("01-03T01", one, 300)), case("same-name-with-other-bytes", "042", refund("01-03", one, 300), refund("01-04", refused("OPERATION_KEY_CONFLICT"), 400, label="-changed")),
        case("two-payers-can-choose-one-name", "042", refund("01-03", one, 300), pay("01-03", view("booked", {"shop": 700, "ana": 340, "ben": 60}, ("2", "300"), debt="110"), "ben", "ana", 40, "debt-1")),
        case("too-little-money-decides-nothing", "042", pay("01-03", poor, "ben", "ana", 150, "debt-1"), pay("01-04", view("booked", {"shop": 950, "ben": 150}), "shop", "ben", 50),
             pay("01-05", view("booked", {"shop": 950, "ben": 0, "ana": 150}, debt="0"), "ben", "ana", 150, "debt-1")),
        case("too-late-is-refused-for-good", "042", refund("01-10T01", view("refused"), 300), refund("01-11", view("refused"), 300)),
        case("too-little-money-and-then-too-late", "042", pay("01-03", poor, "ben", "ana", 150, "debt-1"), pay("01-10T01", view("refused"), "ben", "ana", 150, "debt-1")),
        case("too-late-and-above-the-charge", "042", refund("01-10T01", view("refused"), 1001)), case("too-late-and-by-somebody-else", "042", pay("01-10T01", view("refused"), "ben", "ana", 50, "receipt-1")),
        case("payment-for-something-unknown", "042", pay("01-03", WRONG, "ben", "ana", 40, "debt-2")), case("two-payments-for-one-decision", "042", pay("01-03", view("booked", {"designer": 4000, "buyer": 5000}, owed="2000"), "designer", "buyer", 5000, "decision-1"), pay("01-04", WRONG, "designer", "buyer", 2001, "decision-1", 2)),
        case("a-booked-payment-stays-booked", "042", refund("01-03", one, 300), refund("01-10T01", one, 300)),
        case("payment-for-another-record-keeper", "042", refund("01-03", WRONG, 300, record_keeper="bank")), case("payment-with-another-exponent", "042", refund("01-03", refused("ASSET_MISMATCH"), 300, amount={"asset_id": "fiat:EUR", "exponent": 6, "amount": "300"})),
        case("payment-with-a-working-key", "042", refund("01-03", one, 300, key=key(300, 500)), refund("01-04", NOT_YOU, 201, 2, key=key(300, 500)), refund("01-04", view("booked", {"shop": 500, "ana": 500}, ("3", "500")), 200, 3, key=key(300, 500))),
        case("payment-above-the-limit-of-the-key", "042", refund("01-03", NOT_YOU, 301, key=key(300, 500))), case("payment-with-a-key-that-may-not-spend", "042", refund("01-03", NOT_YOU, 300, key=key(300, 500, "serve"))),
        allowed("allowance-sets-the-ceiling-aside", allow("01-03", aside, 600), pay("01-04", poor, "shop", "ben", 401)), allowed("same-allowance-twice", allow("01-03", aside, 600), allow("01-04", aside, 600)),
        allowed("allowance-above-the-free-money", allow("01-03", poor, 1001)), allowed("allowance-that-the-owner-did-not-sign", allow("01-03", refused("SIGNATURE_INVALID"), 600, {"device": None})),
        allowed("allowance-with-a-working-key", allow("01-03", aside, 600, lasting(600))), allowed("allowance-above-the-limit-of-the-key", allow("01-03", NOT_YOU, 600, lasting(599))),
        allowed("allowance-above-the-total-of-the-key", allow("01-03", NOT_YOU, 600, lasting(600, total=599))), allowed("allowance-with-a-key-that-may-not-spend", allow("01-03", NOT_YOU, 600, lasting(600, purposes="serve"))),
        allowed("allowance-outlives-the-key", allow("01-03", NOT_YOU, 600, lasting(600, "01-19T23:59:59"))),
        offline("paid-offline-and-then-charged", present("01-05", handed_in()), reserve("01-06", WRONG)), offline("charged-and-then-paid-offline", reserve("01-05", view("set-aside", **both)), present("01-06", WRONG)),
        offline("offline-payment-for-something-else", present("01-05", handed_in(), None), reserve("01-06", view("set-aside", presented=["offline-1"], **both))),
        offline("offline-payment-to-somebody-else", present("01-05", handed_in(), payee="ben"), reserve("01-06", view("set-aside", presented=["offline-1"], **both))),
        case("offline-payment-by-somebody-else", "026", allow("01-02", view("signed", {"designer": 8400}, aside={"allowance-1": "600"}), 600, {"designer": None}, owner="designer"),
             present("01-05", view("presented", {"designer": 8400}, aside={"allowance-1": "600"}, presented=["offline-1"])), reserve("01-06", view("set-aside", {"designer": 8400, "shop": 700}, aside={"allowance-1": "600"}, purchases={"acceptance-1": "300"}, presented=["offline-1"]))),
    ])


def clearing():
    def entry(label, debtor, creditor, open_amount, reduce, asset="fiat:EUR", exponent=2):
        return {"obligation_digest": name(label), "debtor": debtor, "creditor": creditor, "asset_id": asset, "exponent": exponent, "open": str(open_amount), "reduce": str(reduce)}

    order = lambda rows: sorted(rows, key=lambda e: e["obligation_digest"])
    calm = lambda *parties: [{"party": p, "changes": []} for p in sorted(parties)]
    change = lambda asset, exponent, delta: {"asset_id": asset, "exponent": exponent, "delta": str(delta)}
    case = lambda i, expect, entries, positions: {"id": i, "requirements": ["TRD-021"], "entries": entries, "positions": positions, "expect": expect}
    ring = order([entry("1", "ana", "ben", 100, 60), entry("2", "ben", "cem", 60, 60), entry("3", "cem", "ana", 90, 60)])
    credits, energy = "credit:guild", "credit:energy-kwh"
    barter = order([entry("4", "ben", "ana", 30, 22, credits, 0), entry("5", "ana", "ben", 90, 88, energy, 0)])
    exact = [{"party": "ana", "changes": [change(energy, 0, 88), change(credits, 0, -22)]}, {"party": "ben", "changes": [change(energy, 0, -88), change(credits, 0, 22)]}]
    good, bad = {"accepted": True}, refused("BINDING_MISMATCH")
    write("clearing", "Entries and positions of a clearing proposal.", [
        case("circle-of-three", good, ring, calm("ana", "ben", "cem")), case("two-kinds-of-credit", good, barter, exact),
        case("change-not-shown", bad, barter, calm("ana", "ben")), case("wrong-sign", bad, barter, [dict(exact[0], party="ben"), dict(exact[1], party="ana")]),
        case("one-party-missing", bad, ring, calm("ana", "ben")), case("extra-party", bad, ring, calm("ana", "ben", "cem", "dia")),
        case("more-than-the-debt", bad, order([entry("1", "ana", "ben", 100, 60), entry("2", "ben", "cem", 59, 60), entry("3", "cem", "ana", 90, 60)]), calm("ana", "ben", "cem")),
        case("nothing-reduced", bad, order([entry("1", "ana", "ben", 100, 0), entry("2", "ben", "ana", 60, 0)]), calm("ana", "ben")),
        case("same-debt-twice", refused("MALFORMED"), order(ring + [ring[0]]), calm("ana", "ben", "cem")), case("not-sorted", refused("MALFORMED"), ring[::-1], calm("ana", "ben", "cem")),
        case("open-chain", bad, order([entry("1", "ana", "ben", 100, 60), entry("2", "ben", "cem", 60, 60)]), calm("ana", "ben", "cem")),
        case("open-chain-with-shown-change", good, order([entry("1", "ana", "ben", 100, 60), entry("2", "ben", "cem", 60, 60)]),
             [{"party": "ana", "changes": [change("fiat:EUR", 2, 60)]}, {"party": "ben", "changes": []}, {"party": "cem", "changes": [change("fiat:EUR", 2, -60)]}]),
    ])


def reservations():
    def at(state, **answers):
        return {"state": state, "answers": {n[1:]: a for n, a in answers.items()}}

    decided = lambda result, expect: {"do": "decided", "result": result, "expect": expect}
    asked = lambda number, expect, **more: {"do": "release", "number": number, **more, "expect": expect}
    others = lambda number, answer, expect: {"do": "others", "number": number, "answer": answer, "expect": expect}
    restored, reminded = (lambda answers, expect, word=word: {"do": word, "answers": answers, "expect": expect} for word in ("restored", "reminded"))
    case = lambda i, *steps: {"id": i, "requirements": ["TRD-022", "TRD-023", "TRD-037"], "steps": list(steps)}
    waiting = at("reserved", n1="agree")
    write("reservations", "One party after its consent: decisions, numbered releases and the answers of the other parties. others/agree means that every other party agreed. A party that has restored a backup answers nothing and applies nothing until it is reminded.", [
        case("committed", decided("committed", at("reduced")), decided("committed", at("reduced"))), case("abandoned", decided("abandoned", at("free"))),
        case("both-results-count-as-abandoned", decided("committed", at("reduced")), decided("abandoned", at("free"))), case("both-results-in-the-other-order", decided("abandoned", at("free")), decided("committed", at("free"))),
        case("the-others-agreed-before-this-party", others("1", "agree", at("reserved")), asked("1", at("free", n1="agree"))),
        case("all-agree-to-a-number-that-somebody-had-refused", asked("1", waiting), others("1", "refuse", waiting), others("1", "agree", at("free", n1="agree"))),
        case("all-agree-after-the-decision-was-applied", asked("1", waiting), others("1", "refuse", waiting), decided("committed", at("reduced", n1="agree")), others("1", "agree", at("free", n1="agree"))),
        case("everyone-agrees-to-release", asked("1", waiting), others("1", "agree", at("free", n1="agree")), decided("committed", at("free", n1="agree"))),
        case("decision-arrives-after-the-answer", asked("1", waiting), decided("committed", waiting), others("1", "refuse", at("reduced", n1="agree"))),
        case("decision-waits-and-the-release-wins", asked("1", waiting), decided("committed", waiting), others("1", "agree", at("free", n1="agree"))),
        case("after-the-decision-every-release-is-refused", decided("committed", at("reduced")), asked("1", at("reduced", n1="refuse")), asked("2", at("reduced", n1="refuse", n2="refuse"))),
        case("an-answer-never-changes", asked("1", at("reserved", n1="refuse"), willing=False), asked("1", at("reserved", n1="refuse")), others("1", "agree", at("reserved", n1="refuse"))),
        case("next-number-after-a-refusal", asked("1", waiting), others("1", "refuse", waiting), asked("2", at("reserved", n1="agree", n2="agree")), others("2", "agree", at("free", n1="agree", n2="agree"))),
        case("two-open-numbers-both-need-a-refusal", asked("1", waiting), asked("2", at("reserved", n1="agree", n2="agree")), decided("committed", at("reserved", n1="agree", n2="agree")),
             others("1", "refuse", at("reserved", n1="agree", n2="agree")), others("2", "refuse", at("reduced", n1="agree", n2="agree"))),
        case("lost-answers-come-back-first", asked("1", waiting), restored({}, at("reserved")), asked("2", at("reserved")), decided("committed", at("reserved")), reminded({"1": "agree"}, waiting), others("1", "refuse", at("reduced", n1="agree"))),
        case("no-answer-was-lost", restored({}, at("reserved")), decided("committed", at("reserved")), reminded({}, at("reduced"))),
        case("answers-again-after-the-others-have-sent-theirs", asked("1", waiting), restored({}, at("reserved")), reminded({"1": "agree"}, waiting), asked("2", at("reserved", n1="agree", n2="agree"))),
    ])


def allowances():
    pay = lambda label, sequence, amount, at="01-10": {"digest": name(label), "sequence": str(sequence), "amount": str(amount), "presented_at": on(at)}

    def case(i, ceiling, overflow, payments, paid, returned, total, *pauses, last="01-20"):
        return {"id": i, "requirements": ["TRD-026"], "ceiling": str(ceiling), "overflow": overflow, "present_by": on("01-20"), "pauses": [[on(a), on(b)] for a, b in pauses], "payments": payments,
                "expect": {"present_by": on(last), "total": str(total), "paid": {p["digest"]: str(a) for p, a in sorted(zip(payments, paid), key=lambda x: x[0]["digest"])}, "returned": str(returned)}}

    a, b, c = pay("a", 1, 120), pay("b", 2, 300), pay("c", 2, 200)
    late = lambda at: [a, pay("b", 2, 300, at)]
    one = [pay("x", 1, 1), pay("y", 1, 1), pay("z", 1, 1)]
    lucky = sorted(p["digest"] for p in one)[:2]
    ordered = sorted((b, c), key=lambda p: p["digest"])
    first = {a["digest"]: 120, ordered[0]["digest"]: min(380, int(ordered[0]["amount"]))}
    first[ordered[1]["digest"]] = 500 - sum(first.values())
    write("allowances", "Valid payments against one allowance, with the instant at which each was presented first. The allowance states present_by, and pauses holds the times in which the record keeper could not receive. "
          "The result holds the present_by that applies, and total and paid of the records that the record keeper signs after the settlement.", [
        case("device-lost-after-one-payment", 500, "share", [a], [120], 380, 120), case("nothing-presented", 500, "share", [], [], 500, 0),
        case("honest-payee-gets-nothing", 100, "share", [pay("honest", 1, 1), pay("friend-1", 2, 100), pay("friend-2", 3, 100)], [0, 50, 50], 0, 201),
        case("exactly-the-ceiling", 500, "share", [b, c], [300, 200], 0, 500),
        dict(case("presented-twice", 500, "share", [a], [120], 380, 120), payments=[a, dict(a, presented_at=on("01-21"))]), case("too-much-shared", 500, "share", [a, b, c], [97, 242, 161], 0, 620),
        case("equal-remainders", 2, "share", one, [int(p["digest"] in lucky) for p in one], 0, 3), case("too-much-first", 500, "first", [a, b, c], [first[p["digest"]] for p in (a, b, c)], 0, 620),
        case("one-came-too-late", 500, "share", late("01-20"), [120, 0], 380, 120), case("one-second-before-the-end", 500, "share", late("01-19T23:59:59"), [120, 300], 80, 420),
        case("late-payment-does-not-lower-the-others", 200, "share", late("01-21"), [120, 0], 80, 120),
        case("pause-moves-the-end", 500, "share", late("01-22T00:59:59"), [120, 300], 80, 420, ("01-19", "01-21"), last="01-22T01"), case("late-also-after-the-pause", 500, "share", late("01-22T01"), [120, 0], 380, 120, ("01-19", "01-21"), last="01-22T01"),
        case("pause-of-300-seconds", 500, "share", late("01-20"), [120, 0], 380, 120, ("01-19", "01-19T00:05")), case("pause-that-began-after-the-end", 500, "share", late("01-20T12"), [120, 0], 380, 120, ("01-20", "01-21")),
        case("second-pause-inside-the-moved-time", 500, "share", late("01-22T12"), [120, 300], 80, 420, ("01-19", "01-21"), ("01-21T12", "01-22T12"), last="01-23T02"),
    ])

    euro = lambda amount, exponent=2: {"asset_id": "fiat:EUR", "exponent": exponent, "amount": str(amount)}
    allowance = {"digest": name("allowance"), "issuer": "bank", "owner": "north", "holder": "device", "payee": "south", "ceiling": euro(500), "not_before": on("01-01"), "expires_at": on("01-15"), "present_by": on("01-20")}
    payment = {"allowance_digest": allowance["digest"], "payee": "south", "amount": euro(120), "sequence": "1", "previous": None, "pays": None, "issued_at": on("01-05"), "signed_by": "device"}
    earlier = {"digest": name("payment 1"), "sequence": "1"}
    owner = lambda limit=500, purposes="spend", ends="01-20": {"north": working_key(purposes, limit, 5000, expires_at=on(ends)), "bank": None}
    keeper = lambda purposes="record-payment", ends="01-20": {"north": None, "bank": working_key(purposes, 0, expires_at=on(ends))}

    def case(i, expect, signers=None, open_to_all=False, before=None, spent=0, rule="025", **changes):
        return {"id": i, "requirements": ["TRD-" + rule], "allowance": dict(allowance, payee=None) if open_to_all else allowance, "allowance_signed_by": signers or {"north": None, "bank": None},
                "payment": {**payment, **changes}, "before": before, "spent": str(spent), "expect": expect}

    good, unsigned, second = {"accepted": True}, refused("SIGNATURE_INVALID"), {"sequence": "2", "previous": earlier["digest"]}
    signed = lambda i, expect, signers: case(i, expect, signers, rule="024")
    write("offline-payments", "What a payee checks while it is cut off: the two signatures of the allowance, and the payment. allowance_signed_by maps each signer to the delegation of its working key, or to null when identity keys signed. "
          "before is the payment before this one, and spent the sum of all payments before it, as far as the payee has them.", [
        case("payment-to-the-named-payee", good), case("payment-to-another-payee", WRONG, payee="coop"), case("allowance-for-any-payee", good, open_to_all=True, payee="coop"),
        case("whole-ceiling", good, amount=euro(500)), case("above-the-ceiling", WRONG, amount=euro(501)), case("nothing-paid", WRONG, amount=euro(0)), case("another-exponent", refused("ASSET_MISMATCH"), amount=euro(120, 6)),
        case("before-the-period", NOT_NOW, issued_at="2026-12-31T23:59:59Z"), case("first-instant-of-the-period", good, issued_at=on("01-01")), case("at-the-end-of-the-period", NOT_NOW, issued_at=on("01-15")),
        case("another-allowance", WRONG, allowance_digest=name("another allowance")), case("signed-by-another-key", unsigned, signed_by="north"), case("says-what-it-pays", good, pays=name("order")),
        case("rest-of-the-ceiling", good, before=earlier, spent=380, **second), case("above-the-ceiling-together-with-those-before-it", WRONG, before=earlier, spent=381, **second),
        case("second-payment", good, before=earlier, spent=100, **second), case("second-payment-without-the-first-at-hand", good, **second), case("second-payment-without-a-link", WRONG, sequence="2"), case("first-payment-with-a-link", WRONG, previous=earlier["digest"]),
        case("number-left-out", WRONG, before=earlier, sequence="3", previous=earlier["digest"]), case("linked-to-another-payment", WRONG, before=earlier, sequence="2", previous=name("payment 9")),
        signed("owner-did-not-sign", unsigned, {"bank": None}), signed("record-keeper-did-not-sign", unsigned, {"north": None}), signed("both-used-working-keys", good, {**owner(), "bank": keeper()["bank"]}),
        signed("owner-key-ends-too-early", NOT_YOU, owner(ends="01-19")), signed("owner-key-may-not-spend", NOT_YOU, owner(purposes="serve")), signed("ceiling-above-the-limit-of-the-owner-key", NOT_YOU, owner(499)),
        signed("record-keeper-key-ends-too-early", NOT_YOU, keeper(ends="01-19")), signed("record-keeper-key-has-another-purpose", NOT_YOU, keeper("offer")),
    ])

    paid = lambda label, sequence, previous, amount: {"digest": name(label), "sequence": str(sequence), "previous": previous and name(previous), "amount": str(amount)}
    one, two, twin, fork = paid("p1", 1, None, 100), paid("p2", 2, "p1", 100), paid("p1 again", 1, None, 50), paid("p3", 3, "p1", 50)
    case = lambda i, expect, *payments: {"id": i, "requirements": ["TRD-027"], "ceiling": "500", "payments": list(payments), "expect": sorted(p["digest"] for p in expect)}
    large, unlinked = paid("p2 large", 2, "p1", 401), paid("p2 other", 2, "p9", 50)
    write("double-use", "Payments with one allowance that were presented. The result lists those that together prove that the holder used the allowance twice.", [
        case("clean-chain", [], one, two), case("two-first-payments", [one, twin], one, two, twin), case("same-sequence", [two, unlinked], one, two, unlinked), case("same-payment-before-both", [two, fork], one, two, fork), case("one-payment-presented-twice", [], one, one),
        case("clean-chain-up-to-the-ceiling", [], one, paid("p2 rest", 2, "p1", 400)), case("clean-chain-above-the-ceiling", [one, large], one, large), case("nothing-presented", []),
    ])


def corrections():
    observation = {"type": "wwap.observation", "digest": name("observation"), "issuer": "ana", "subject": "ben", "acceptance_digest": None, "order_digest": name("order"), "issued_at": on("01-10")}
    totals = {"type": "wwap.attestation", "digest": name("totals"), "issuer": "guild", "subject": "ben", "period_start": "2026-01-01T00:00:00Z", "period_end": on("01-01"), "issued_at": on("01-01")}
    licence = {"type": "wwap.attestation", "digest": name("licence"), "issuer": "board", "subject": "ben", "period_start": "2026-01-01T00:00:00Z", "period_end": "2028-01-01T00:00:00Z", "issued_at": on("01-01")}
    new = lambda record, **changes: {**record, "digest": name("new " + record["digest"]), "issued_at": on("01-12"), **changes}
    note = lambda kind, issuer, replacement=None: {"kind": kind, "issuer": issuer, "replacement": replacement and replacement["digest"]}

    def case(i, expect, record, *notices, others=()):
        return {"id": i, "requirements": ["TRD-028"], "record": record, "notices": list(notices), "others": {r["digest"]: r for r in others}, "expect": expect}

    same = lambda record, disputed=False: {"use": record["digest"], "show": [record["digest"]], "disputed": disputed}
    corrected = lambda i, expect, replacement, issuer="ana", record=observation: case(i, expect, record, note("corrected", issuer, replacement), others=[replacement])
    both = lambda old, record: {"use": record["digest"], "show": sorted((old["digest"], record["digest"])), "disputed": False}
    write("corrections", "A statement about past work or a permission, and the notices about it. others holds the replacements. use is the record that a reader goes by, null when there is none any more, and show lists the records that it shows.", [
        case("no-notice", same(observation), observation), case("an-observation-is-not-taken-back", same(observation, True), observation, note("withdrawn", "ana")), case("disputed", same(observation, True), observation, note("disputed", "ben")),
        case("confirmed", same(observation), observation, note("confirmed", "cem")), case("withdrawn-by-somebody-else", NOT_YOU, observation, note("withdrawn", "ben")),
        corrected("corrected", both(observation, new(observation)), new(observation)), corrected("corrected-by-somebody-else", NOT_YOU, new(observation, issuer="ben"), "ben"),
        corrected("replacement-by-somebody-else", WRONG, new(observation, issuer="cem")), corrected("replacement-about-another-job", WRONG, new(observation, order_digest=name("order 2"))),
        corrected("replacement-about-another-person", WRONG, new(observation, subject="cem")), case("corrected-without-a-replacement", WRONG, observation, note("corrected", "ana")),
        case("totals-of-the-past-are-not-taken-back", same(totals, True), totals, note("withdrawn", "guild")), corrected("totals-corrected", both(totals, new(totals)), new(totals), "guild", totals),
        corrected("totals-replaced-by-another-period", WRONG, new(totals, period_end=on("01-02")), "guild", totals),
        case("a-permission-can-be-ended", {"use": None, "show": [licence["digest"]], "disputed": False}, licence, note("withdrawn", "board")),
    ])


def licences():
    rule, other = name("nursing law, part 2"), name("driving licence")
    licence = {"issuer": "board", "subject": "nurse", "criterion": rule, "period_start": "2026-01-01T00:00:00Z", "period_end": on("06-01"), "claims": [{"name": "Registered nurse", "unit": "person", "exponent": None, "count": "1", "out_of": None}],
               "unresolved": "0", "population": rule, "issued_at": "2026-01-01T00:00:00Z", "expires_at": on("06-01")}

    def case(i, expect, at="03-01", known_at="02-28T12", withdrawn=False, claim=None, **changes):
        attestation = {**licence, **changes, "claims": [{**licence["claims"][0], **(claim or {})}]}
        return {"id": i, "requirements": ["TRD-039"], "attestation": attestation, "issuers": ["board"], "criterion": rule, "withdrawn": withdrawn, "at": on(at), "known_at": on(known_at), "recent_seconds": 86400, "expect": expect}

    current = {"report": "current"}
    write("licences", "A reader checks an attestation that states a permission under criterion. issuers are those that it relies on. known_at says how recent its identity records and notices are, and recent_seconds what its policy asks for.", [
        case("current", current), case("cut-off-for-three-days", {"report": "as-of", "time": on("02-26")}, known_at="02-26"), case("name-says-something-else", current, claim={"name": "Chief physician"}),
        case("issuer-is-not-relied-on", NOT_YOU, issuer="club"), case("another-permission", WRONG, criterion=other, population=other), case("last-second", current, at="05-31T23:59:59", known_at="05-31T12"), case("has-ended", NOT_NOW, at="06-01", known_at="05-31T12"),
        case("has-not-begun", NOT_NOW, period_start=on("03-02")), case("ended-early-by-its-issuer", NOT_NOW, withdrawn=True), case("ends-later-than-it-says", WRONG, expires_at=None),
        case("totals-are-no-permission", WRONG, claim={"count": "47", "out_of": "50"}), case("counts-jobs", WRONG, claim={"unit": "job"}), case("counted-by-another-rule", WRONG, population=other), case("something-unresolved", WRONG, unresolved="1"),
    ])


def presentations():
    first, second = sorted((name("licence"), name("totals")))

    def case(i, expect, at="03-01T09:05", nonce="request-7", subject="nurse", **changes):
        shown = {"issuer": "nurse", "audience": "clinic", "nonce": "request-7", "records": [first, second], "issued_at": on("03-01T09"), "expires_at": on("03-01T09:10"), **changes}
        return {"id": i, "requirements": ["TRD-039"], "presentation": shown, "records": {first: {"subject": "nurse"}, second: {"subject": subject}}, "reader": "clinic", "nonce": nonce, "at": on(at), "expect": expect}

    write("presentations", "The clinic asked with the request request-7 and reads the reply. records maps each digest to the record that came with it.", [
        case("shown-to-its-reader", {"accepted": True}), case("made-for-another-reader", WRONG, audience="agency"), case("answer-to-an-older-request", WRONG, nonce="request-8"), case("record-about-somebody-else", WRONG, subject="sister"),
        case("too-late", NOT_NOW, at="03-01T09:10"), case("shown-by-somebody-else", WRONG, issuer="sister"),
    ])


def follow_ups():
    action = {"digest": name("action"), "second_observer": "neighbour", "follow_up_by": on("03-10")}
    note = lambda issuer="neighbour", kind="confirmed", subject="action": {"kind": kind, "issuer": issuer, "subject": name(subject)}
    case = lambda i, expect, *notices, **changes: {"id": i, "requirements": ["TRD-034"], "action": {**action, **changes}, "notices": list(notices), "expect": {"follow_up_by": expect}}
    write("follow-ups", "An assisted action and the notices about it. The result is the instant before which somebody else has to follow up, or null when the second observer has confirmed the record.", [
        case("second-observer-confirmed", None, note()), case("second-observer-says-nothing", on("03-10")), case("somebody-else-confirmed", on("03-10"), note("recorder")), case("second-observer-disputes", on("03-10"), note(kind="disputed")),
        case("confirmation-of-another-record", on("03-10"), note(subject="another action")), case("no-second-observer", on("03-10"), second_observer=None),
    ])
    returning = [dict(s, if_silent="return") for s in table()["slices"]]
    case = lambda i, expect, slices=returning, **changes: {"id": i, "requirements": ["TRD-048"], "order": table(slices=slices, **changes), "expect": expect}
    write("assisted-orders", "An order that was placed for a person who acts without a device.", [
        case("two-days-and-an-arbiter", {"accepted": True}, object_within_seconds=172800), case("less-than-two-days", WRONG, object_within_seconds=172799), case("without-an-arbiter", WRONG, object_within_seconds=172800, arbiter=None),
        case("silence-pays-one-person", WRONG, [dict(returning[0], if_silent="release"), *returning[1:]], object_within_seconds=172800),
    ])


def funding():
    euro, credits = {"asset_id": "fiat:EUR", "exponent": 2}, {"asset_id": "credit:guild", "exponent": 0}
    pledge = lambda label, counted, held_at, keeper="bank", amount=None, hold=None: {"digest": name(label), "hold_digest": name("hold " + (hold or label)), "amount": amount or dict(euro, amount=str(counted)),
                                                                                     "counted": str(counted), "held_at": held_at, "record_keeper": keeper}
    early = "2027-03-01T00:00:00Z"
    a, b = pledge("a", 6000, early), pledge("b", 3300, early)

    def case(i, pledges, result, total, counted):
        return {"id": i, "requirements": ["TRD-032"], "minimum": "10000", "closes_at": "2027-04-01T00:00:00Z", "record_keepers": ["bank"], "count_asset": euro,
                "rates": [dict(credits, numerator="1050", denominator="1")], "pledges": pledges,
                "expect": {"result": result, "counted_total": str(total), "pledges": sorted(p["digest"] for p in counted)}}

    write("funding", "Pledges to one funding round with a goal of 10000.", [
        case("goal-missed", [a, b], "not-met", 9300, [a, b]), case("goal-reached-exactly", [a, b, pledge("c", 700, early)], "met", 10000, [a, b, pledge("c", 700, early)]),
        case("late-money-does-not-count", [a, b, pledge("c", 700, "2027-04-01T00:00:00Z")], "not-met", 9300, [a, b]), case("promise-without-money", [a, b, pledge("c", 700, None)], "not-met", 9300, [a, b]),
        case("giver-writes-a-larger-value", [a, b, pledge("c", 10000, early, amount=dict(euro, amount="1"))], "not-met", 9300, [a, b]),
        case("credits-by-the-rate", [a, b, pledge("c", 1050, early, amount=dict(credits, amount="1"))], "met", 10350, [a, b, pledge("c", 1050, early)]),
        case("asset-without-a-rate", [a, b, pledge("c", 700, early, amount={"asset_id": "fiat:USD", "exponent": 2, "amount": "700"})], "not-met", 9300, [a, b]),
        case("two-pledges-with-one-hold", [a, b, pledge("b-again", 3300, early, hold="b")], "not-met", 9300, [min((b, pledge("b-again", 3300, early)), key=lambda p: p["digest"]), a]),
        case("nothing-pledged", [], "not-met", 0, []), case("unknown-record-keeper", [a, b, pledge("c", 700, early, "friend")], "not-met", 9300, [a, b]),
    ])
    mine, other = name("pledge 1"), name("pledge 2")
    waiting, given, back = (hold_view(state, {"all": (6000, "04-20")}, said) for state, said in (("confirmed", {}), ("finished", {"all": PAID}), ("finished", {"all": BACK})))
    later = hold_view("confirmed", {"all": (6000, "04-23T01")}, {})
    result = lambda at, expect, said, *listed, by="decider", signed="04-05": step("funded", at, expect, issuer=by, result=said, pledges=sorted(listed), recorded_at=on(signed))
    case = lambda i, *steps: {"id": i, "requirements": ["TRD-010", "TRD-031", "TRD-032"], "round": {"decider": "decider", "decide_by": on("04-10"), "give_up_at": on("04-20")}, "pledge": mine, "amount": "6000", "steps": [tick("03-01", waiting), *steps]}
    write("pledge-holds", "The hold of one pledge at a listed record keeper, from its first revision. The one slice is called all here. Released money goes to the steward, and returned money to the giver.", [
        case("goal-reached", result("04-06", given, "met", mine, other)), case("goal-reached-without-this-pledge", result("04-06", back, "met", other)), case("goal-missed", result("04-06", back, "not-met", mine, other)),
        case("no-result", tick("04-19T23:59:59", waiting), tick("04-20", back)), case("result-after-the-money-went-back", tick("04-20", back), result("04-21", back, "met", mine)),
        case("result-arrives-late-but-in-time", tick("04-12", waiting), result("04-13", given, "met", mine)), case("result-by-somebody-else", result("04-06", NOT_YOU, "met", mine, by="steward")),
        case("same-result-again", result("04-06", given, "met", mine), result("04-07", given, "met", mine)),
        case("pause-moves-the-last-date", pause("04-19", "04-22", later), result("04-23T00:59:59", given, "met", mine)), case("no-result-after-a-pause", pause("04-19", "04-22", later), tick("04-23T01", back)),
        case("pause-that-began-after-the-money-went-back", pause("04-20", "04-22", back)),
    ])


def rates():
    euro, table_ = {"asset_id": "fiat:EUR", "exponent": 2}, [{"asset_id": "credit:guild", "exponent": 0, "numerator": "1050", "denominator": "1"}, {"asset_id": "fiat:JPY", "exponent": 0, "numerator": "100", "denominator": "161"}]
    case = lambda i, amount, expect: {"id": i, "requirements": ["TRD-031"], "count_asset": euro, "rates": table_, "amount": amount, "expect": {"counted": expect}}
    write("rates", "The value of a pledge in the count asset. null means that the pledge does not count.", [
        case("count-asset", dict(euro, amount="6000"), "6000"), case("rounded-down", {"asset_id": "fiat:JPY", "exponent": 0, "amount": "1000"}, "621"), case("whole-rate", {"asset_id": "credit:guild", "exponent": 0, "amount": "2"}, "2100"),
        case("asset-without-a-rate", {"asset_id": "fiat:USD", "exponent": 2, "amount": "6000"}, None), case("another-exponent", {"asset_id": "fiat:EUR", "exponent": 6, "amount": "60000000"}, None),
    ])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    groups = {f.__name__: f for f in (forms, shares, debts, observers, reviews, orders, holds, trials, accounts, clearing, reservations, allowances, corrections, licences, presentations, rates, funding, follow_ups)}
    for group in sys.argv[1:] or groups:
        groups[group]()
