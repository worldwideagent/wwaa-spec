#!/usr/bin/env python3
"""Write the WWAP Ledger test vectors: python3 standard/tools/make_ledger_vectors.py

All data is invented. Signatures are placeholders in an unknown suite, because the core vectors test them. Only _signed_certificates() makes real ones, with public test keys.
Roots and states are computed here in a second way, without wwap_ledger.py, and the rows of a state are written by hand.
"""
import calendar
import copy
import hashlib
import json
import os

from slh_dsa import SLHDSA
from wwap_core import HERE, SCHEMAS, b64, canonical, digest, instant, key_id, raw_digest, signed_bytes, unb64

OUT = os.path.join(HERE, "vectors", "ledger")
SIGNED = {"signatures": [{"suite": "urn:example:form-only/1", "key_id": "k" + "0" * 32, "value": "AAAA"}]}
KEY = "k" + "1" * 32


def write(group, about, cases, records=None):
    assert len({c["id"] for c in cases}) == len(cases), group
    head = {"document": "WWAP-LEDGER", "document_version": 1, "group": group, "about": about}
    named = ' "records": {\n' + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in records.items()) + "\n },\n" if records else ""
    text = json.dumps(head, indent=1)[:-2] + ",\n" + named + ' "cases": [\n' + ",\n".join("  " + json.dumps(c) for c in cases) + "\n ]\n}\n"
    json.loads(text)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, group + ".json"), "w", encoding="utf-8") as file:
        file.write(text)
    print(f"{group}: {len(cases)} cases")


def refused(code):
    return {"error": code}


NOT_NOW, NOT_YOU, WRONG, ENDED, MISSING, CONFLICT, FORM, FUNDS, BUSY, TOO_LOW = map(refused, (
    "NOT_CURRENT", "NOT_AUTHORIZED", "BINDING_MISMATCH", "EPOCH_ENDED", "EVIDENCE_MISSING", "BOOK_CONFLICT", "MALFORMED", "FUNDS_NOT_AVAILABLE", "BUSY", "LIMIT_TOO_LOW"))
OK = {"accepted": True}


def case(name, needs, expect, note=None, **given):
    return {"id": name, "requirements": ["LDG-%03d" % n for n in needs], **({"note": note} if note else {}), **given, "expect": expect}


def story(name, needs, steps, note=None, **given):
    return {"id": name, "requirements": ["LDG-%03d" % n for n in needs], **({"note": note} if note else {}), **given, "steps": steps}


def at(hour, minute=0, second=0, day=1):
    return f"2027-03-{day:02d}T{hour:02d}:{minute:02d}:{second:02d}Z"


def name(text):
    return raw_digest(("ledger vector " + text).encode())


def raw(text):
    return bytes.fromhex(text.split(":")[1])


def N(value):
    return raw_digest(canonical(value))


def by_name(*items):
    return sorted(items, key=lambda n: n["name"])


# LDG-006 and LDG-007, worked out from the text and not with the reference
def tiles(names):
    """All levels of tiles, from the bottom."""
    levels, items = [], [raw(n) for n in names]
    while True:
        levels.append([b"".join(items[i:i + 16]) for i in range(0, len(items), 16)] or [b""])
        if len(levels[-1]) == 1:
            return levels
        items = [raw(raw_digest(t)) for t in levels[-1]]


def root(names):
    return raw_digest(tiles(names)[-1][0])


def path(names, position):
    out = []
    for level in tiles(names):
        position //= 16
        out.append(b64(level[position]))
    return out


KEYS = {"balance": "account part asset_id exponent", "name": "name", "spent": "identity key_id asset_id exponent", "limit": "book asset_id exponent", "book": "book", "transit": "book sequence"}


def key(row):
    return N({m: row[m] for m in ["row"] + KEYS[row["row"]].split()})


def node(rows, start=""):
    here = sorted((key(r), N(r)) for r in rows if key(r).split(":")[1].startswith(start))
    if len(here) <= 16:
        return b"\x00" + b"".join(raw(k) + raw(v) for k, v in here)
    out = b"\x01"
    for digit in "0123456789abcdef":
        below = [r for r in rows if key(r).split(":")[1].startswith(start + digit)]
        out += raw(raw_digest(node(below, start + digit))) if below else bytes(64)
    return out


def state(rows):
    return {"count": str(len(rows)), "root": raw_digest(node(rows)) if rows else "shake256-512:" + "0" * 128}


def nodes(rows, wanted):
    """The nodes from the first one to the place of this key."""
    out, start = [], ""
    while True:
        below = [r for r in rows if key(r).split(":")[1].startswith(start)]
        if not below:
            return out
        out.append(b64(node(rows, start)))
        if len(below) <= 16:
            return out
        start = wanted.split(":")[1][:len(start) + 1]


# People, books and entries
A, B, C, D, NEW, STRANGER, WITNESS = (name(x) for x in ("member a", "member b", "member c", "member d", "new member", "stranger", "witness"))
BUYER, MAKER, FRIEND = name("buyer"), name("maker"), name("friend")
KEEPER = name("keeper of an older ledger")
EUR = {"asset_id": "fiat:EUR", "exponent": 6}
RULES = {"entries_per_day": 1000, "accounts_per_day": 10, "opens_with": [], "prices": [], "compare_above": [], "reversible": [{**EUR, "amount": "3000"}], "owed_for_seconds": 7776000,
         "witnesses": [{"account": "bank", "identity": WITNESS}, {"account": "cash", "identity": WITNESS}], "witnesses_needed": 1, "limits": [], "readers": [], "document": None}


def book_record(**k):
    return {"type": "wwap.book", "version": 1, "book": None, "previous": None, "term": "0", "ledger_version": 1, "issuer": A, "writers": [A, B], "members": sorted([A, B, C, D]), "quorum": 3, "gather_seconds": 10, "pulse_seconds": 3600,
            "silent_seconds": 600, "keep_seconds": 34560000, "standby": None, "standby_quorum": None, "replace_seconds": None, "rescue_seconds": None, "rescue": None, "rules": RULES, "carried": None, "enter_by": None, "nonce": "book-1", "issued_at": at(8), **k, **SIGNED}


FIRST = book_record()
BOOK = digest(FIRST)


def consents(record, who=None, when=at(8, 5)):
    who = who or sorted((set(record["writers"]) | set(record["members"]) | set(record["standby"] or ())) - {record["issuer"]})
    return [{"type": "wwap.book-consent", "version": 1, "issuer": x, "book_record": digest(record), "issued_at": when, **SIGNED} for x in who]


def entry(position, kind, when, book=BOOK, **k):
    return {"type": "wwap.entry", "version": 1, "book": book, "position": str(position), "kind": kind, "records": [], "names": [], "spent": [], "by": None, "from": None, "to": None, "limits": [], "postings": [],
            "results": [], "since": None, "nonce": f"n{position}", "recorded_at": when, **k}


def money(account, part, delta, asset=EUR):
    return {"account": account, "part": part, **asset, "delta": str(delta)}


def postings(*items):
    return sorted((money(*x) for x in items), key=lambda p: (p["account"], p["part"], p["asset_id"], p["exponent"]))


def paid_in(what, account, amount, book=BOOK, issuer=WITNESS, asset=EUR, until=at(8)):
    """What a witness says about money from outside. until is the instant from which nobody can take it back, by default at once."""
    return {"type": "wwap.paid-in", "version": 1, "issuer": issuer, "book": book, "name": what, "account": account, "amount": {**asset, "amount": str(amount)}, "rule": "Invented rule 4, money sent by the payer" if until == at(8) else "Invented rule 7, a payer can ask for its money",
            "reversible_until": until, "issued_at": at(8), **SIGNED}


def paid_out(what, cause, amount, **k):
    """What a witness says about money that left: a payment that was taken back, or the order of an owner."""
    return {"type": "wwap.paid-out", "version": 1, "issuer": WITNESS, "book": cause.get("book", BOOK), "name": what, "account": cause.get("account", cause["issuer"]), "amount": {**cause["amount"], "amount": str(amount)}, "for": digest(cause),
            "rule": "Invented rule 7, the payer asked for its money", "issued_at": at(8), **k, **SIGNED}


def called(what, last=None, until=None):
    return {"name": what, "last": last, "until": until}


def balance(account, part, delta, asset=EUR):
    return {"row": "balance", "account": account, "part": part, **asset, "delta": str(delta)}


def name_row(what, position, until=None):
    return {"row": "name", "name": what, "position": str(position), "until": until}


def head(entries, rows, when, epoch=0, writer=A, term=0, book=BOOK):
    return {"type": "wwap.checkpoint", "version": 1, "book": book, "term": str(term), "epoch": str(epoch), "writer": writer, "size": str(len(entries)), "root": root([digest(e) for e in entries]),
            "state": state(rows), "issued_at": when, **SIGNED}


def say(who, statement, record, history=None, **k):
    history = history or record.get("start") or record
    return {"type": "wwap.cosign", "version": 1, "issuer": who, "book": record["book"], "term": record["term"], "epoch": record.get("epoch", "0"), "statement": statement, "subject": digest(record),
            "size": history["size"], "root": history["root"], "ready_from": None, "issued_at": record["issued_at"], **k, **SIGNED}


def all_say(who, statement, record, **k):
    return [say(x, statement, record, **k) for x in who]


def turn(entries, when, epoch=1, writer=B, covered=None, reason="silent", book=BOOK):
    return {"type": "wwap.turn", "version": 1, "book": book, "term": "0", "epoch": str(epoch), "writer": writer, "start": {"size": str(len(entries)), "root": root([digest(e) for e in entries])},
            "last_covered": covered, "reason": reason, "issued_at": when, **SIGNED}


def without(record, *members):
    return {k: v for k, v in record.items() if k not in members}


# An ordinary day: a deposit, money on hold for an order, its release, and a later deposit
SCOPE = N(["wwap.acceptance", MAKER, BUYER, "order-7"])
QUOTE, QUOTE_ENDS = name("quote"), at(12)
BANK, CASH = "outside:bank/2027-03-01 No. 17", "outside:cash/18"
SPENT = {"identity": BUYER, "key_id": KEY, **EUR}
RECEIPT = {"type": "wwap.receipt", "version": 1, "issuer": A, "receipt_id": "r1"}
FROM_BANK, FROM_CASH = paid_in(BANK, BUYER, 5000), paid_in(CASH, FRIEND, 100)
ORDER = {"type": "wwap.acceptance", "version": 1, "caller": BUYER, "audience": MAKER, "operation_key": "order-7"}
EVENT = {"type": "wwap.event", "version": 1, "issuer": MAKER, "event_id": "delivered-7"}
PAPERS = {"from-bank": FROM_BANK, "from-cash": FROM_CASH, "order": ORDER, "event": EVENT}
E0 = entry(0, "post", at(9), records=[digest(FROM_BANK)], names=[called(BANK)], postings=postings((BUYER, "free", 5000), ("own", "free", -5000)))
E1 = entry(1, "post", at(10), records=[digest(ORDER)], names=by_name(called(SCOPE), called(QUOTE, None, QUOTE_ENDS)), spent=[{**SPENT, "delta": "1200", "until": at(0, day=20)}], by=BUYER,
           postings=postings((BUYER, "free", -1200), (BUYER, "held", 1200)), results=[RECEIPT])
E2 = entry(2, "post", at(11), records=[digest(EVENT)], names=[called(SCOPE, "1", QUOTE_ENDS)], by=MAKER, postings=postings((BUYER, "held", -1200), (MAKER, "free", 1150), ("own", "free", 50)))
E3 = entry(3, "post", at(12), records=[digest(FROM_CASH)], names=[called(CASH)], postings=postings((FRIEND, "free", 100), ("own", "free", -100)))
SPENT_ROW = {"row": "spent", **SPENT, "delta": "1200", "until": at(0, day=20)}
R0 = [balance(BUYER, "free", 5000), balance("own", "free", -5000), name_row(BANK, 0)]
R1 = [balance(BUYER, "free", 3800), balance(BUYER, "held", 1200), balance("own", "free", -5000), name_row(BANK, 0), name_row(SCOPE, 1), name_row(QUOTE, 1, QUOTE_ENDS), SPENT_ROW]
R2 = [balance(BUYER, "free", 3800), balance(MAKER, "free", 1150), balance("own", "free", -4950), name_row(BANK, 0), name_row(SCOPE, 2, QUOTE_ENDS), name_row(QUOTE, 1, QUOTE_ENDS), SPENT_ROW]
R3 = [balance(BUYER, "free", 3800), balance(MAKER, "free", 1150), balance(FRIEND, "free", 100), balance("own", "free", -5050), name_row(BANK, 0), name_row(CASH, 3), SPENT_ROW]
DAY, ROWS = [E0, E1, E2, E3], [R0, R1, R2, R3]
DAY_NAMES = [digest(e) for e in DAY]


def after(entries, rows, full=False):
    return {"size": str(len(entries)), "root": root([digest(e) for e in entries]), "state": state(rows), **({"rows": sorted(rows, key=canonical)} if full else {})}


def enter(item, expect, **more):
    return {"do": "enter", "entry": item, **more, "expect": expect}


# One group after the other
def forms():
    checkpoint, second = head(DAY[:2], R1, at(10, 1)), turn(DAY[:2], at(10, 30), covered=at(10, 1))
    good = {
        "wwap.book": FIRST, "wwap.book-consent": consents(FIRST)[0], "wwap.entry": E1, "wwap.checkpoint": checkpoint, "wwap.cosign": say(B, "seen", checkpoint), "wwap.turn": second,
        "wwap.transfer": transfer(), "wwap.certificate": certificate(),
        "wwap.book-read": {"type": "wwap.book-read", "version": 1, "issuer": BUYER, "audience": A, "book": BOOK, "known_term": None, "positions": ["1"], "names": sorted([name("x"), name("y")]), "nonce": "q1", "issued_at": at(9), **SIGNED}}
    assert set(good) == {n for n in SCHEMAS["ledger"]["$defs"] if n.startswith("wwap.")}
    rule = {"wwap.book": 1, "wwap.book-consent": 1, "wwap.entry": 3, "wwap.checkpoint": 8, "wwap.cosign": 9, "wwap.turn": 15, "wwap.transfer": 27, "wwap.certificate": 14, "wwap.book-read": 37}
    cases = []

    def add(what, kind, record, expect, rules=None):
        cases.append(case(what, rules or [rule[kind]], expect, expected_type=kind, record=record))
    for kind, record in good.items():
        short = kind[5:]
        add(short, kind, record, OK)
        add(short + "-unknown-member", kind, {**record, "colour": "blue"}, FORM)
        add(short + "-member-missing", kind, without(record, "book_record" if short == "book-consent" else "book"), FORM)
    add("other-type", "wwap.turn", checkpoint, WRONG)
    add("entry-for-a-certificate", "wwap.certificate", E1, WRONG)
    later = book_record(book=BOOK, previous=BOOK, term="1", enter_by=at(13), nonce="book-2")
    add("book-of-a-later-term", "wwap.book", later, OK)
    many, five = [name("many %d" % i) for i in range(14)], [A, B, C, D, NEW]
    guard, thirteen = lambda **k: {**dict(standby=RESERVE[:4], standby_quorum=3, replace_seconds=604800, rescue_seconds=259200), **k}, {"members": sorted(many[:13]), "quorum": 9, "writers": sorted(many[:13])[:5], "issuer": sorted(many[:13])[0]}
    held_by = lambda who: {**RULES, "witnesses": [{"account": "bank", "identity": who}]}
    slow, slower = guard(pulse_seconds=86400, replace_seconds=88500), guard(silent_seconds=64800, replace_seconds=604800, rescue_seconds=268200)  # these terms wait for 88,500 and 134,100 seconds
    for what, change, expect, rules in (
            ("with-standby-members", guard(), OK, [2, 59]), ("with-thirteen-members-and-thirteen-standby-members", {**thirteen, **guard(standby=sorted(name("spare %d" % i) for i in range(13)), standby_quorum=9)}, OK, [2, 59]),
            ("standby-without-a-quorum", guard(standby_quorum=None), FORM, [59]), ("standby-without-replace-seconds", guard(replace_seconds=None), FORM, [59]), ("standby-without-rescue-seconds", guard(rescue_seconds=None), FORM, [59]),
            ("replace-seconds-without-standby", {"replace_seconds": 604800}, FORM, [59]), ("rescue-seconds-without-standby", {"rescue_seconds": 259200}, FORM, [59]), ("three-standby-members", guard(standby=RESERVE[:3]), FORM, [2, 59]),
            ("half-of-the-standby-members", guard(standby=RESERVE[:6]), FORM, [2, 59]), ("standby-members-not-sorted", guard(standby=RESERVE[3::-1]), FORM, [59]), ("standby-member-is-a-member", guard(standby=sorted([D, *RESERVE[:3]])), FORM, [59]),
            ("standby-member-is-a-witness", guard(rules=held_by(RESERVE[0])), FORM, [52, 59]), ("replaces-within-a-day", guard(replace_seconds=86399), FORM, [59]), ("rescue-within-three-days", guard(rescue_seconds=259199), FORM, [59]),
            ("replaces-while-the-writers-can-still-change", slow, FORM, [59]), ("replaces-one-second-later", {**slow, "replace_seconds": 88501}, OK, [59]), ("rescue-before-twice-this-time", {**slower, "rescue_seconds": 268199}, FORM, [59]), ("rescue-after-twice-this-time", slower, OK, [59]),
            ("with-standby-members-and-a-quorum-of-all", guard(quorum=4), FORM, [2, 59]), ("first-writer-is-no-member", {"issuer": STRANGER, "writers": [STRANGER, A]}, OK, [1]), ("first-writer-is-no-member-and-there-are-standby-members", guard(issuer=STRANGER, writers=[STRANGER, A]), FORM, [1, 59]),
            ("first-record-of-a-rescue", {"rescue": rescued(G_LINE, at(11, 1))["rescue"]}, WRONG, [1, 59, 61])):
        add("book-" + what, "wwap.book", {**FIRST, **change}, expect, rules)
    again = rescued(G_LINE, at(11, 1))
    for what, change, expect in (("without-standby-members", {}, OK), ("with-new-standby-members", guard(standby=RESERVE[2:6]), OK), ("with-enter-by", {"enter_by": at(13, day=4)}, WRONG), ("with-a-carried-ledger", {"carried": {"last": "shop ledger, block 1", "state": state([]), "keeper": KEEPER}}, WRONG),
                                 ("old-members-not-sorted", {"rescue": {**again["rescue"], "old_members": again["rescue"]["old_members"][::-1]}}, FORM), ("without-the-last-instant", {"rescue": without(again["rescue"], "last_covered")}, FORM)):
        add("book-of-a-rescue-" + what, "wwap.book", {**again, **change}, expect, [1, 59, 61])
    add("cosign-stop", "wwap.cosign", for_rescue("stop", again, G_LINE, (C,))[0], OK, [9, 60])
    add("cosign-rescue", "wwap.cosign", for_rescue("rescue", again, G_LINE, RESERVE[:1], ROUND)[0], OK, [9, 61])
    price, both, sees = {**EUR, "amount": "2"}, sorted([WITNESS, STRANGER], reverse=True), lambda *pairs, needed=1: {"rules": {**RULES, "witnesses": [{"account": x, "identity": who} for x, who in pairs], "witnesses_needed": needed}}
    for what, change, expect, rules in (
            ("quorum-of-all", {"quorum": 4}, OK, [2]), ("quorum-half-of-six", {"members": sorted(many[:6]), "quorum": 3, "writers": five}, FORM, [2]),
            ("quorum-half", {"quorum": 2}, FORM, [2]), ("quorum-above-members", {"quorum": 5}, FORM, [2]), ("three-members", {"members": sorted([A, B, C])}, FORM, [1]),
            ("fourteen-members", {"members": sorted(many), "quorum": 9}, FORM, [1]), ("members-not-sorted", {"members": sorted([A, B, C, D], reverse=True)}, FORM, [1]),
            ("one-writer", {"writers": [A]}, FORM, [1]), ("issuer-not-first-writer", {"writers": [B, A]}, WRONG, [1]), ("keeps-too-short", {"keep_seconds": 34559999}, FORM, [1, 43]),
            ("first-with-previous", {"previous": name("x")}, WRONG, [1]), ("first-with-enter-by", {"enter_by": at(13)}, WRONG, [1]), ("thirteen-members", {"members": sorted(many[:13]), "quorum": 9, "writers": five}, OK, [1, 2]),
            ("thirteen-members-and-four-writers", {"members": sorted(many[:13]), "quorum": 9, "writers": five[:4]}, FORM, [1, 2]), ("gathers-for-61-seconds", {"gather_seconds": 61}, FORM, [1, 44]),
            ("two-prices-in-one-asset", {"rules": {**RULES, "prices": [price, price]}}, FORM, [52]), ("witnesses-not-sorted", sees(("cash", WITNESS), ("bank", WITNESS)), FORM, [52]), ("two-witnesses-of-one-account", sees(("bank", WITNESS), ("bank", STRANGER)), FORM, [52, 53]),
            ("one-witness-where-two-are-needed", sees(("bank", WITNESS), needed=2), FORM, [52, 53]), ("three-witnesses-of-one-account-where-two-are-needed", sees(*(("bank", x) for x in sorted([WITNESS, STRANGER, FRIEND])), needed=2), OK, [52, 53]),
            ("four-witnesses-of-one-account-where-two-are-needed", sees(*(("bank", x) for x in sorted([WITNESS, STRANGER, FRIEND, MAKER])), needed=2), FORM, [52, 53]), ("one-witness-twice", sees(("bank", WITNESS), ("bank", WITNESS), needed=2), FORM, [52, 53]),
            ("no-account-outside", sees(), OK, [5, 52]),
            ("witness-of-an-account-with-a-slash", sees(("bank/1", WITNESS)), FORM, [52, 53]),
            ("readers-not-sorted", {"rules": {**RULES, "readers": both}}, FORM, [52]), ("no-witness-needed", {"rules": {**RULES, "witnesses_needed": 0}}, FORM, [5, 52]), ("writer-is-a-witness", sees(("bank", B)), FORM, [5, 52]),
            ("limits-for-two-books", {"rules": {**RULES, "limits": most(1000, P, Q)}}, OK, [28, 52]), ("limits-not-sorted", {"rules": {**RULES, "limits": most(1000, P, Q)[::-1]}}, FORM, [28, 52]), ("two-limits-for-one-book", {"rules": {**RULES, "limits": most(1000, P) * 2}}, FORM, [28, 52])):
        add("book-" + what, "wwap.book", {**FIRST, **change}, expect, rules)
    add("book-of-another-version-of-this-document", "wwap.book", {**FIRST, "ledger_version": 2}, refused("UNSUPPORTED_RECORD"))
    older = {"last": "shop ledger, block 1", "state": state([]), "keeper": KEEPER}
    add("book-carried-in-a-later-term", "wwap.book", {**later, "carried": older}, WRONG, [1, 48])
    add("book-that-takes-over-an-older-ledger", "wwap.book", {**FIRST, "carried": older}, OK, [1, 48])
    add("book-carried-without-a-keeper", "wwap.book", {**FIRST, "carried": without(older, "keeper")}, FORM, [1, 48])
    add("entry-out-without-open-numbers", "wwap.entry", payment_to_q(), OK, [3, 29])
    for what, change, rules in (
            ("signed", SIGNED, [3]), ("postings-not-sorted", {"postings": E1["postings"][::-1]}, [3]), ("posting-of-zero", {"postings": [{**E0["postings"][0], "delta": "0"}]}, [3, 4]), ("name-twice", {"names": [E1["names"][0]] * 2}, [3, 41]),
            ("result-with-signatures", {"results": [{**RECEIPT, **SIGNED}]}, [3, 32]), ("account-of-nobody", {"postings": postings(("bank", "free", 1), ("own", "free", -1))}, [4]),
            ("part-unknown", {"postings": postings((BUYER, "gone", 1), ("own", "free", -1))}, [4]), ("open-numbers-not-sorted", {"from": link(name("book n"), 1, entry=name("sent"), open=["2", "0"], refused="0")}, [3, 29]), ("name-with-other-letters", {"names": [called("outside:bank/Z\u00fcrich 1")]}, [41])):
        add("entry-" + what, "wwap.entry", {**E1, **change}, FORM, rules)
    one = {"size": "1", "root": root([digest(E0)])}
    for what, result, expect in (
            ("no-type", without(RECEIPT, "type"), FORM),
            ("no-version", without(RECEIPT, "version"), FORM),
            ("boolean-version", {**RECEIPT, "version": True}, FORM),
            ("new-version", {**RECEIPT, "version": 2}, refused("UNSUPPORTED_RECORD"))):
        add("entry-result-" + what, "wwap.entry", {**E1, "results": [result]}, expect, [3, 32])
    add("cosign-ready", "wwap.cosign", say(NEW, "ready", later, one, ready_from={"held": "0", "checked": "0"}), OK)
    add("cosign-ready-from-nowhere", "wwap.cosign", say(NEW, "ready", later, one), WRONG)
    add("cosign-seen-with-ready-from", "wwap.cosign", say(B, "seen", checkpoint, ready_from={"held": "0", "checked": "0"}), WRONG)
    add("turn-epoch-zero", "wwap.turn", {**second, "epoch": "0"}, FORM)
    seconds = calendar.timegm((2027, 3, 1, 10, 30, 0))
    add("turn-epoch-of-this-second", "wwap.turn", {**second, "epoch": str(seconds)}, OK)
    add("turn-epoch-of-the-next-second", "wwap.turn", {**second, "epoch": str(seconds + 1)}, FORM)
    add("turn-with-two-signers", "wwap.turn", {**second, "reason": "planned", "signatures": SIGNED["signatures"] + [{**SIGNED["signatures"][0], "key_id": KEY}]}, OK, [13, 15])
    dear = {**EUR, "amount": "9"}
    for what, change, expect, rules in (
            ("two-amounts-that-can-be-used", {"reversible": [dear, dear]}, FORM, [52, 54]), ("nothing-can-be-used-early", {"reversible": []}, OK, [52, 54]), ("others-owe-for-an-hour", {"owed_for_seconds": 3600}, OK, [52, 57]), ("others-owe-for-less-than-an-hour", {"owed_for_seconds": 3599}, FORM, [52, 57])):
        add("book-" + what, "wwap.book", {**FIRST, "rules": {**RULES, **change}}, expect, rules)
    both_numbers = {**EUR, "reversible": "5", "missing": "0"}
    shows = lambda *rows, **k: {**checkpoint, "extensions": {"outside/1": list(rows)}, **k}
    for what, record, expect in (("shows-the-risk", shows(both_numbers), OK), ("shows-the-risk-in-no-asset", shows(), FORM), ("shows-one-number", shows(without(both_numbers, "missing")), FORM), ("shows-one-asset-twice", shows(both_numbers, both_numbers), FORM),
                                 ("shows-the-risk-as-critical", shows(both_numbers, critical_extensions=["outside/1"]), FORM),
                                 ("unknown-critical-risk", {**checkpoint, "extensions": {"outside/2": [both_numbers]}, "critical_extensions": ["outside/2"]}, refused("UNSUPPORTED_CRITICAL"))):
        add("checkpoint-" + what, "wwap.checkpoint", record, expect, [56])
    for what, change, expect in (("passes-a-book-twice", {"via": [name("book n")]}, WRONG), ("amount-zero", {"amount": {**EUR, "amount": "0"}}, FORM), ("period-empty", {"expires_at": at(9)}, FORM),
                                 ("three-books-between", {"via": [name("clearing %d" % i) for i in range(3)]}, OK), ("four-books-between", {"via": [name("clearing %d" % i) for i in range(4)]}, FORM),
                                 ("for-31-days", {"expires_at": "2027-04-01T09:00:00Z"}, OK), ("for-longer-than-31-days", {"expires_at": "2027-04-01T09:00:01Z"}, FORM)):
        add("transfer-" + what, "wwap.transfer", {**transfer(), **change}, expect)
    question = good["wwap.book-read"]
    add("book-read-anonymous", "wwap.book-read", without({**question, "issuer": None, "audience": None}, "signatures"), OK)
    add("book-read-anonymous-with-audience", "wwap.book-read", without({**question, "issuer": None}, "signatures"), WRONG)
    add("book-read-unsigned-with-a-name", "wwap.book-read", without(question, "signatures"), WRONG)
    add("book-read-names-not-sorted", "wwap.book-read", {**question, "names": question["names"][::-1]}, FORM)
    write("forms", "The structure of one record of each type, and members that have to fit each other. The signatures are placeholders in an unknown suite. wwap.entry and wwap.certificate have none.", cases)


def quorums():
    numbers = [(4, 3, 1, 1), (4, 4, 0, 3), (5, 4, 1, 2), (7, 5, 2, 2), (7, 4, 3, 0), (10, 7, 3, 3), (13, 9, 4, 4)]
    says = lambda lost, bad, places_lost, places_bad: {"can_be_lost": lost, "can_be_dishonest": bad, "places_lost": places_lost, "places_dishonest": places_bad}
    cases = [case(f"{q}-of-{n}", [2], says(lost, bad, lost, bad), members=n, quorum=q) for n, q, lost, bad in numbers]
    for what, n, q, places, expect in (("three-at-one-place", 7, 5, [3, 1, 1, 1, 1], says(2, 2, 0, 0)), ("two-places-with-two", 7, 5, [1, 2, 1, 2, 1], says(2, 2, 1, 1)), ("quorum-of-all-and-a-place-with-two", 5, 5, [2, 1, 1, 1], says(0, 4, 0, 3)),
                                       ("pairs", 13, 9, [2, 2, 2, 2, 2, 2, 1], says(4, 4, 2, 2)), ("a-member-without-a-place", 7, 5, [3, 1, 1, 1], WRONG)):
        cases.append(case(what, [2], expect, members=n, quorum=q, places=places))
    for n, q, m, p, expect in ((13, 9, 13, 9, {**says(4, 4, 4, 4), "standby_can_be_lost": 4, "standby_can_be_dishonest": 4, "rescue_needs": 5}), (7, 5, 4, 3, {**says(2, 2, 2, 2), "standby_can_be_lost": 1, "standby_can_be_dishonest": 1, "rescue_needs": 3}), (7, 5, 4, 2, FORM), (4, 4, 4, 3, FORM)):
        cases.append(case(f"{q}-of-{n}-with-{p}-of-{m}-standby-members", [2, 60], expect, members=n, quorum=q, standby=m, standby_quorum=p))
    for n, q, k, enough, warns in ((13, 9, 5, 1, True), (13, 9, 8, 4, True), (13, 9, 9, 5, False), (4, 3, 2, 1, True), (4, 3, 3, 2, False)):
        cases.append(case(f"rescue-with-{k}-of-{n}-old-members", [2], {"old_members": k, "cheating_old_members_enough": enough, "warns": warns}, members=n, quorum=q, old_members=k))
    cases += [case(f"{q}-of-{n}", [2], FORM, members=n, quorum=q) for n, q in ((4, 2), (4, 5), (3, 2), (14, 9), (13, 6))]
    write("quorums", "How many members can be lost before nobody can move money, and how many dishonest ones the numbers tolerate. places has the number of members behind each place. Without it every member has a place of its own. "
          "rescue_needs is how many old members a rescue needs. old_members is how many took part in one, and the result is what software shows about the term that it began. warns says that fewer cheating members are enough for two histories than in an ordinary term.", cases)


def books():
    records = {"deposit": E0, "hold": E1, "release": E2, "later-deposit": E3}
    cases = [story("ordinary-day", [3, 4, 6, 7, 41], [enter(n, after(DAY[:i + 1], ROWS[i], True), also="rows") for i, n in enumerate(records)],
                   "The names of the quote and of the order leave with the entry at 12:00. The total of the working key stays until its delegation ends.")]
    two, release = [enter("deposit", after(DAY[:1], R0)), enter("hold", after(DAY[:2], R1))], enter("release", after(DAY[:3], R2))

    def bad(what, rules, change, expect, note=None):
        cases.append(story(what, rules, two + [enter({**E2, **change}, expect), release], note))
    bad("deltas-do-not-add-up", [4], {"postings": postings((BUYER, "held", -1200), (MAKER, "free", 1150), ("own", "free", 49))}, WRONG, "A refused entry changes nothing, so the good one after it is accepted.")
    bad("deltas-of-two-exponents", [4], {"postings": postings((BUYER, "held", -1200), (MAKER, "free", 1200, {**EUR, "exponent": 2}))}, WRONG)
    bad("wrong-position", [3], {"position": "3"}, WRONG)
    bad("another-book", [3], {"book": name("another book")}, WRONG)
    bad("earlier-than-the-entry-before", [3], {"recorded_at": at(9, 59, 59)}, WRONG)
    bad("unknown-kind", [3], {"kind": "urn:example:lottery/1"}, refused("UNSUPPORTED_CRITICAL"))
    bad("limits-in-a-post", [3], {"limits": [{"book": name("book n"), **EUR, "amount": "5"}]}, WRONG)
    bad("turn-with-postings", [3, 17], {"kind": "turn", "names": []}, WRONG)
    for kind in ("turn", "members"):
        bad("two-records-in-" + kind, [3], {"kind": kind, "by": None, "names": [], "spent": [], "postings": [], "results": [], "records": sorted([name("one"), name("two")])}, WRONG)
    bad("more-than-held", [4], {"postings": postings((BUYER, "held", -1201), (MAKER, "free", 1201))}, FUNDS)
    bad("more-than-free", [4], {"postings": postings((BUYER, "free", -3801), (MAKER, "free", 3801))}, FUNDS)
    bad("own-held-below-zero", [4], {"postings": postings((MAKER, "free", 1), ("own", "held", -1))}, FUNDS)
    bad("nobody-allowed-it", [5], {"records": []}, NOT_YOU)
    bad("nobody-is-named-who-pays", [3, 5], {"by": None, "names": [], "postings": postings((BUYER, "free", -5), (MAKER, "free", 5))}, NOT_YOU)
    bad("limit-by-somebody", [3], {"kind": "limit", "names": [], "postings": [], "limits": [{"book": Q, **EUR, "amount": "5"}]}, WRONG, "Only post and out have the member by.")
    new_money = {"by": None, "names": [called("outside:bank/x")], "postings": postings((MAKER, "free", 5), ("own", "free", -5))}
    bad("money-from-nowhere", [5], {**new_money, "names": []}, NOT_YOU)
    bad("money-without-a-record", [5], {**new_money, "records": []}, NOT_YOU)
    bad("money-from-outside-on-an-order", [5], {**new_money, "by": MAKER}, NOT_YOU)
    bad("too-many-digits", [4], {**new_money, "postings": postings((MAKER, "free", 10 ** 38 - 1), ("own", "free", 1 - 10 ** 38))}, WRONG, "The balance of own would need 39 digits.")
    most = {**E2, **new_money, "postings": postings((MAKER, "free", 10 ** 38 - 5001), ("own", "free", 5001 - 10 ** 38))}
    cases.append(story("as-many-digits-as-allowed", [4, 41], two + [enter(most, after(DAY[:2] + [most], [balance("own", "free", 1 - 10 ** 38) if r.get("account") == "own" else r for r in R1] + [balance(MAKER, "free", 10 ** 38 - 5001), name_row("outside:bank/x", 2)]))]))
    bad("money-in-transit-by-hand", [4, 29], {"postings": postings(("book:" + name("book n"), "held", 5), ("own", "free", -5))}, WRONG)
    bad("name-used-before", [41], {"names": [called(SCOPE, None, QUOTE_ENDS)]}, NOT_NOW, "The same acceptance would be counted twice.")
    bad("wrong-last", [41], {"names": [called(SCOPE, "0", QUOTE_ENDS)]}, WRONG)
    bad("last-without-a-row", [41], {"names": [called(N(["wwap.payment", BUYER, "p1"]), "1")]}, WRONG)
    bad("until-before-the-entry", [41], {"names": [called(SCOPE, "1", at(10, 59, 59))]}, WRONG)
    bad("spent-below-zero", [3, 7], {"spent": [{**SPENT, "delta": "-1201", "until": at(0, day=20)}]}, WRONG)
    to_zero = {**E2, "spent": [{**SPENT, "delta": "-1200", "until": at(0, day=20)}]}
    cases.append(story("spent-back-to-zero", [3, 7], two + [enter(to_zero, after(DAY[:2] + [to_zero], [{**r, "delta": "0"} if r["row"] == "spent" else r for r in R2]))]))
    bad("working-key-ends-earlier", [3, 7], {"spent": [{**SPENT, "delta": "1", "until": at(0, day=19)}]}, WRONG, "The book knows a delegation that ends on the 20th.")
    bad("pause-without-its-name", [19], {"since": at(10, 30)}, WRONG)
    bad("name-of-a-pause-without-one", [19], {"names": by_name(called("pause"), called(SCOPE, "1", QUOTE_ENDS))}, WRONG)
    alone = {**E2, "by": None}
    cases.append(story("released-after-a-date", [3], two + [enter(alone, after(DAY[:2] + [alone], R2))], "The book acts by itself. Only an entry that lowers the free part of an identity needs by."))
    for what, last, expect in (("name-after-its-end", None, NOT_NOW), ("name-after-its-end-with-its-last-place", "1", WRONG)):
        again = entry(3, "post", at(12), records=[digest(ORDER)], names=[called(QUOTE, last, at(12))], by=BUYER, postings=postings((BUYER, "free", -1), (MAKER, "free", 1)))
        cases.append(story(what, [41], two + [release, enter(again, expect), enter("later-deposit", after(DAY, R3))], "The name has left the state at 12:00, but entry 1 has it, and a name is never used again."))
    own_names = {"what-lowers-a-free-part-has-no-name": [], "what-lowers-a-free-part-continues-a-matter": [called(SCOPE, "1", QUOTE_ENDS)]}
    for what, names in own_names.items():
        bad(what, [41], {"by": BUYER, "names": names, "postings": postings((BUYER, "free", -5), (MAKER, "free", 5))}, WRONG, "A record that lowers a free part begins its own matter there.")
    pays_back = N(["wwap.payment", MAKER, "back-7"])
    returned = entry(3, "post", at(11, 30), records=[name("payment back")], names=by_name(called(SCOPE, "2", QUOTE_ENDS), called(pays_back, None, QUOTE_ENDS)), by=MAKER, spent=[{**SPENT, "delta": "-200", "until": at(0, day=20)}], postings=postings((BUYER, "free", 200), (MAKER, "free", -200)))
    rows = [balance(BUYER, "free", 4000), balance(MAKER, "free", 950), balance("own", "free", -4950), name_row(BANK, 0), name_row(SCOPE, 3, QUOTE_ENDS), name_row(pays_back, 3, QUOTE_ENDS), name_row(QUOTE, 1, QUOTE_ENDS), {**SPENT_ROW, "delta": "1000"}]
    cases.append(story("money-returned-to-a-working-key", [3, 7, 41], two + [release, enter(returned, after(DAY[:3] + [returned], rows))]))
    end = entry(1, "members", at(10), records=[name("next book record")])
    cases.append(story("nothing-after-the-end-of-a-term", [10, 21], two[:1] + [enter(end, after([E0, end], R0)), enter({**E3, "position": "2"}, ENDED)]))
    revoked = entry(1, "post", at(10), records=[name("revocation")], names=[called(BUYER)])
    cases.append(story("revocation", [41, 51], two[:1] + [enter(revoked, after([E0, revoked], R0 + [name_row(BUYER, 1)]))]))
    limit = entry(1, "limit", at(9, 30), limits=[{"book": Q, **EUR, "amount": "1000"}])
    moved, before, rest = "book:" + Q, R0 + [limit_row(Q, 1000)], [balance("own", "free", -5000), name_row(BANK, 0), limit_row(Q, 1000)]
    begin = [enter("deposit", after([E0], R0)), enter(limit, after([E0, limit], before))]
    cases.append(story("limit-for-itself", [28], [begin[0], enter({**limit, "limits": [{"book": BOOK, **EUR, "amount": "1"}]}, WRONG)]))
    got = entry(2, "in", at(10), records=[name("transfer")], **{"from": link(Q, 0, entry=name("sent"), open=["1"], refused="0")}, postings=postings((MAKER, "free", 7), (moved, "free", -7)))
    paid = entry(2, "out", at(10), records=sorted([name("transfer"), name("limit")]), names=[called(SCOPE, None, at(12))], by=BUYER, to=link(Q, 0, account=BUYER, entry=None, open=None), postings=postings((BUYER, "free", -7), (moved, "held", 7)))
    passed = entry(2, "pass", at(10), records=paid["records"], **{"from": got["from"]}, to=link(CLEAR, 0, account=BUYER, entry=None, open=None), postings=postings((moved, "free", -7), ("book:" + CLEAR, "held", 7)))
    returned = entry(3, "back", at(10, 1), to=link(Q, 0, account=BUYER, entry=name("decision"), open=None), postings=postings((moved, "held", -7), (BUYER, "free", 7)))
    done = entry(3, "taken", at(10, 1), to=link(Q, 0, account=None, entry=name("decision"), open=["1"]), postings=postings((moved, "held", -7), (moved, "free", 7)))
    transfer_row, less = name_row(SCOPE, 2, at(12)), balance(BUYER, "free", 4993)
    has_got, has_paid = rest + [balance(BUYER, "free", 5000), balance(MAKER, "free", 7), balance(moved, "free", -7), counters(Q, taken=1)], rest + [less, balance(moved, "held", 7), transfer_row, counters(Q, 1), transit(Q, 0, BUYER, 7)]
    has_passed = rest + [balance(BUYER, "free", 5000), balance(moved, "free", -7), balance("book:" + CLEAR, "held", 7), counters(Q, taken=1), counters(CLEAR, 1), transit(CLEAR, 0, BUYER, 7)]
    sent = begin + [enter(paid, after([E0, limit, paid], has_paid))]
    other_way = {**passed, "to": {**passed["to"], "book": Q}, "postings": postings((moved, "free", -7), (moved, "held", 7))}
    good_ones = {"in": (29, begin, got, has_got), "out": (29, begin, paid, has_paid), "pass": (50, begin, passed, has_passed), "back": (30, sent, returned, rest + [balance(BUYER, "free", 5000), transfer_row, counters(Q, 1, 1)]),
                 "taken": (49, sent, done, rest + [less, balance(moved, "free", 7), transfer_row, counters(Q, 1)])}
    for kind, what, wrong in (
            ("in", "credits-own", {"postings": postings(("own", "free", 7), (moved, "free", -7))}), ("in", "credits-nobody", {"postings": postings((moved, "free", -7), ("book:" + CLEAR, "free", 7))}),
            ("in", "counts-refusals-wrong", {"from": {**got["from"], "refused": "1"}}), ("in", "leaves-out-a-number", {"from": {**got["from"], "sequence": "1", "open": ["2"]}}),
            ("in", "credits-an-older-account", {"postings": postings(("old:account-0042", "free", 7), (moved, "free", -7))}), ("in", "keeps-the-decided-number-open", {"from": {**got["from"], "open": ["0", "1"]}}),
            ("out", "to-itself", {"to": {**paid["to"], "book": BOOK}, "postings": postings((BUYER, "free", -7), ("book:" + BOOK, "held", 7))}), ("out", "with-a-decision", {"to": {**paid["to"], "entry": name("x")}}), ("out", "with-open-numbers", {"to": {**paid["to"], "open": ["0"]}}),
            ("out", "by-nobody", {"by": None}), ("out", "by-somebody-else", {"by": FRIEND}), ("out", "lowers-own", {"postings": postings((BUYER, "free", -6), (moved, "held", 7), ("own", "free", -1))}),
            ("out", "without-an-owner", {"to": {**paid["to"], "account": None}}), ("pass", "back-to-the-same-book", {m: other_way[m] for m in ("to", "postings")}), ("pass", "without-an-owner", {"to": {**passed["to"], "account": None}}),
            ("back", "of-a-payment-not-in-transit", {"to": {**returned["to"], "sequence": "1"}}), ("back", "without-a-decision", {"to": {**returned["to"], "entry": None}}), ("back", "for-another-owner", {"to": {**returned["to"], "account": FRIEND}}),
            ("back", "with-open-numbers", {"to": {**returned["to"], "open": ["1"]}}), ("taken", "without-open-numbers", {"to": {**done["to"], "open": None}}), ("taken", "while-the-number-is-open", {"to": {**done["to"], "open": ["0", "1"]}}),
            ("taken", "without-a-decision", {"to": {**done["to"], "entry": None}}), ("taken", "names-an-owner", {"to": {**done["to"], "account": BUYER}})):
        rule, steps, item, rows = good_ones[kind]
        line = [s["entry"] if isinstance(s["entry"], dict) else E0 for s in steps] + [item]
        cases.append(story(f"{kind}-{what}", [rule], steps + [enter({**item, **wrong}, WRONG), enter(item, after(line, rows))]))
    leap = lambda position, number, numbers: {**got, "position": str(position), "from": link(Q, number, entry=name("sent %d" % number), open=numbers, refused="0")}
    first, all_open, credited = leap(2, 256, [str(n) for n in range(256)] + ["257"]), [str(n) for n in range(256)], lambda n: rest + [balance(BUYER, "free", 5000), balance(MAKER, "free", 7 * n), balance(moved, "free", -7 * n)]
    last = leap(3, 257, all_open + ["258"])
    cases.append(story("open-numbers-are-full", [29], begin + [enter(first, after([E0, limit, first], credited(1) + [counters(Q, still=all_open + ["257"])])), enter(leap(3, 258, all_open + ["259"]), WRONG),
                                                                enter(last, after([E0, limit, first, last], credited(2) + [counters(Q, still=all_open + ["258"])]))],
                       "256 numbers are passed over, and no other one can be. The next number is decided as before. That the payments waited for 30 days is assumed here."))
    write("books", "The state of a book after each entry. An entry is the name of a record or the record itself. rows are sorted by their canonical bytes. That the signed records behind an entry are good is assumed here.", cases, records)


def histories():
    leaves = lambda n: [raw_digest(str(i).encode()) for i in range(n)]
    cases = [case(f"root-of-{n}", [6], {"root": root(leaves(n))}, count=n) for n in (0, 1, 2, 16, 17, 256, 257, 4097)]
    for size, position in ((1, 0), (17, 16), (300, 0), (300, 299), (4097, 4096)):
        cases.append(case(f"path-{position}-of-{size}", [6], {"leaf": raw_digest(str(position).encode())}, size=str(size), root=root(leaves(size)), position=str(position), tiles=path(leaves(size), position)))
    good = path(leaves(300), 20)
    changed = good[0][:100] + ("A" if good[0][100] != "A" else "B") + good[0][101:]
    for what, change in (("another-root", {"root": root(leaves(299))}), ("behind-the-end", {"position": "300"}), ("a-tile-is-missing", {"tiles": good[:2]}), ("a-tile-too-many", {"tiles": good + good[2:]}),
                         ("a-digest-changed", {"tiles": [changed] + good[1:]}), ("size-says-less", {"size": "256"})):
        cases.append(case("path-" + what, [6], WRONG, **{**dict(size="300", root=root(leaves(300)), position="20", tiles=good), **change}))
    longer = dict(size="300", root=root(leaves(300)))
    history = lambda names: {"size": str(len(names)), "root": root(names)}
    cases.append(case("300-extends-0", [6], {"extends": True}, **longer, shorter=history([]), tiles=[]))
    cases.append(case("empty-prefix-with-a-path", [6], WRONG, **longer, shorter=history([]), tiles=path(leaves(300), 0)))
    for short in (1, 15, 16, 17, 32, 256, 257, 299, 300):
        cases.append(case(f"300-extends-{short}", [6], {"extends": True}, **longer, shorter=history(leaves(short)), tiles=path(leaves(300), short - 1)))
    cases.append(case("300-does-not-extend-another-17", [6], {"extends": False}, **longer, shorter=history(leaves(16) + [name("other")]), tiles=path(leaves(300), 16)))
    cases.append(case("extends-with-a-path-of-another-entry", [6], WRONG, **longer, shorter=history(leaves(17)), tiles=path(leaves(300), 270)))
    cases.append(case("shorter-is-longer", [6], WRONG, **longer, shorter=history(leaves(301)), tiles=path(leaves(300), 299)))
    write("histories", "Roots, paths and the check that a longer history extends a shorter one. Digest number i of each list is the raw-bytes digest of the decimal digits of i.", cases)


def states():
    row = lambda i: name_row(raw_digest(str(i).encode()), i)
    rows = lambda n: [row(i) for i in range(n)]
    cases = [case(f"rows-{n}", [7], {"state": state(rows(n))}, count=n) for n in (0, 1, 16, 17, 400)]
    many, some = rows(400), rows(20)
    first_digit = lambda i: key(row(i)).split(":")[1][0]
    used = {first_digit(i) for i in range(20)}
    absent = next(i for i in range(400, 9999) if first_digit(i) not in used)
    inside = next(i for i in range(400, 9999) if first_digit(i) in used)
    for what, all_rows, i in (("one-of-400", many, 7), ("one-of-3", rows(3), 2), ("not-there-and-no-node", some, absent), ("not-there-in-its-node", some, inside)):
        cases.append(case(what, [7], {"row": N(row(i)) if i < len(all_rows) else None}, state=state(all_rows), key=key(row(i)), nodes=nodes(all_rows, key(row(i)))))
    cases.append(case("nothing-in-an-empty-book", [7], {"row": None}, state=state([]), key=key(row(1)), nodes=[]))
    cases.append(case("not-there-and-a-node-too-many", [7], WRONG, state=state(some), key=key(row(absent)), nodes=nodes(some, key(row(absent))) + nodes(some, key(row(0)))[1:]))
    good = nodes(many, key(row(7)))
    for what, change in (("a-node-is-missing", good[:-1]), ("a-node-too-many", good + good[-1:]), ("nodes-of-another-state", nodes(rows(399), key(row(7))))):
        cases.append(case(what, [7], WRONG, state=state(many), key=key(row(7)), nodes=change))
    write("states", "The state over many rows, and the proof of one row or of its absence. Row number i has row name, the raw-bytes digest of the decimal digits of i as name, position i and until null. row in expect is the digest N(row), or null when the book has no such row.", cases)


R2_AT_NOON = [r for r in R2 if r.get("until") != QUOTE_ENDS]
R4 = [name_row(CASH, 4) if r.get("name") == CASH else r for r in R3]


def next_term(entries, when=at(12), **k):
    """The second term with a new member in the place of d, and the entry that names it."""
    record = book_record(**{**dict(book=BOOK, previous=BOOK, term="1", members=sorted([A, B, C, NEW]), enter_by=at(13), nonce="book-2", issued_at=at(11, 30)), **k})
    return record, entry(len(entries), "members", when, records=[digest(record)])


def certificate(entries=None, rows=None, positions=(1,), when=at(11, 1), who=(A, C, D), **k):
    entries, rows = entries or DAY[:3], rows or R2
    checkpoint, names = head(entries, rows, when, **k), [digest(e) for e in entries]
    return {"type": "wwap.certificate", "version": 1, "book": BOOK, "terms": [{"record": FIRST, "consents": consents(FIRST), "proof": None}],
            "head": {"turn": None, "checkpoint": checkpoint, "cosigns": all_say(who, "checkpoint", checkpoint)}, "entries": [{"entry": entries[i], "tiles": path(names, i)} for i in positions]}


def entered(record, end):
    """One of the terms of a certificate: this record, entered at the end of the ordinary day."""
    entries = DAY[:3] + [end]
    last = head(entries, R2_AT_NOON, at(12, 1))
    return {"record": record, "consents": consents(record), "proof": {"head": {"turn": None, "checkpoint": last, "cosigns": all_say((A, B, C), "checkpoint", last)}, "entry": end, "tiles": path([digest(e) for e in entries], 3)}}


def certificates():
    good, cases = certificate(positions=(0, 1)), []

    def proven(record, entries, positions):
        return {"term_record": digest(record), "size": str(len(entries)), "root": root([digest(e) for e in entries]), "entries": [str(p) for p in positions]}

    def add(what, rules, expect, note=None, base=good, known=None, accepted=BOOK, quoted=None, **change):
        out = copy.deepcopy(base)
        for place, value in change.items():
            *way, last = [int(p) if p.isdigit() else p for p in place.split("__")]
            spot = out
            for step in way:
                spot = spot[step]
            spot[last] = value
        cases.append(case(what, rules, expect, note, certificate=out, accepted=accepted, known=known, **({"quoted": quoted} if quoted else {})))
    checkpoint = good["head"]["checkpoint"]
    add("two-entries", [12, 14], proven(FIRST, DAY[:3], [0, 1]))
    add("only-the-head", [12, 14], proven(FIRST, DAY[:3], []), entries=[])
    add("term-known", [14], proven(FIRST, DAY[:3], [0, 1]), known="first", terms=[])
    add("term-not-known", [14], MISSING, terms=[])
    add("too-few-members", [12, 14], NOT_YOU, head__cosigns=all_say((A, C), "checkpoint", checkpoint))
    add("one-member-twice", [12, 14], NOT_YOU, head__cosigns=all_say((A, C, C), "checkpoint", checkpoint))
    add("a-stranger", [12, 14], NOT_YOU, head__cosigns=all_say((A, C, D, STRANGER), "checkpoint", checkpoint))
    add("only-seen", [9, 14, 40], WRONG, "The statement seen covers nothing.", head__cosigns=all_say((A, C, D), "seen", checkpoint))
    add("statements-about-another-checkpoint", [14], WRONG, head__cosigns=all_say((A, C, D), "checkpoint", head(DAY[:3], R2, at(11, 2))))
    for what, change in (("size", {"size": "2"}), ("root", {"root": name("x")}), ("epoch", {"epoch": "1"})):
        add("statements-with-another-" + what, [9, 14], WRONG, head__cosigns=all_say((A, C, D), "checkpoint", checkpoint, **change))
    for what, change in (("term", {"term": 1}), ("book", {"book": name("x")})):
        odd = head(DAY[:3], R2, at(11, 1), **change)
        add("head-of-another-" + what, [14], WRONG, entries=[], head__checkpoint=odd, head__cosigns=all_say((A, C, D), "checkpoint", odd))
    add("entry-of-another-book", [3, 14], WRONG, base=certificate([E0, {**E1, "book": name("x")}], R1))
    other = head(DAY[:3], R2, at(11, 1), writer=B)
    add("not-the-writer", [12, 14], NOT_YOU, head__checkpoint=other, head__cosigns=all_say((A, C, D), "checkpoint", other))
    add("a-consent-is-missing", [1, 14], NOT_YOU, terms__0__consents=consents(FIRST, [B, C, C]))
    add("another-book-than-accepted", [14], NOT_YOU, accepted=name("another book"))
    add("entry-changed", [14], WRONG, entries__0__entry={**E0, "nonce": "other"})
    add("entry-behind-the-head", [14], WRONG, entries__0__entry=E3)
    second = turn(DAY[:2], at(10, 40), covered=at(10, 1))
    e2 = entry(2, "turn", at(10, 41), records=[digest(second)], names=[called("pause")], since=at(10, 1))
    entries = DAY[:2] + [e2]
    late = certificate(entries, R1 + [name_row("pause", 2)], (2,), at(10, 42), epoch=1, writer=B)
    late["head"]["turn"] = {"record": second, "cosigns": all_say((B, C, D), "turn", second)}
    add("second-epoch", [14, 15], proven(FIRST, entries, [2]), base=late)
    at_start = head(DAY[:2], R1, at(10, 41), 1, B)
    add("second-epoch-has-entered-nothing-yet", [14, 15], proven(FIRST, DAY[:2], [1]), base=late, head__checkpoint=at_start, head__cosigns=all_say((B, C, D), "checkpoint", at_start), entries=[{"entry": E1, "tiles": path(DAY_NAMES[:2], 1)}])
    add("second-epoch-without-its-turn", [14, 15], WRONG, base=late, head__turn=None)
    add("turn-without-a-quorum", [14, 15], NOT_YOU, base=late, head__turn__cosigns=all_say((B, C), "turn", second))
    for what, odd in (("turn-of-another-epoch", {**second, "epoch": "2"}), ("turn-starts-behind-the-head", turn(DAY, at(10, 40), covered=at(10, 1)))):
        add(what, [14, 15], WRONG, base=late, head__turn={"record": odd, "cosigns": all_say((B, C, D), "turn", odd)})
    odd, by_c = turn(DAY[:2], at(10, 40), covered=at(10, 1), writer=C), {**late["head"]["checkpoint"], "writer": C}
    add("turn-to-somebody-else", [14, 15], NOT_YOU, base=late, head={"turn": {"record": odd, "cosigns": all_say((B, C, D), "turn", odd)}, "checkpoint": by_c, "cosigns": all_say((B, C, D), "checkpoint", by_c)})
    new, end = next_term(DAY[:3])
    e4 = {**E3, "position": "4", "recorded_at": at(12, 30)}
    entries = DAY[:3] + [end, e4]
    present, names = head(entries, R4, at(12, 31), term=1), [digest(e) for e in entries]
    both = {**good, "terms": good["terms"] + [entered(new, end)], "head": {"turn": None, "checkpoint": present, "cosigns": all_say((A, C, NEW), "checkpoint", present)},
            "entries": [{"entry": e, "tiles": path(names, i)} for i, e in ((1, E1), (4, e4))]}

    def changed(**change):
        """The same second term with another record that is entered in the same way, so that only this member is wrong."""
        record = {**new, **change}
        return entered(record, {**end, "records": [digest(record)]})
    add("second-term", [14, 20, 21], proven(new, entries, [1, 4]), "An entry of the first term is proven by the head of the second one.", base=both)
    ending = both["terms"][1]["proof"]["head"]
    add("first-part-of-the-terms", [14, 37], proven(FIRST, entries[:4], []), "Not every term fits into one message. This part ends with the last covered checkpoint of the first term, and the next case goes on from there.", head=ending, entries=[])
    add("second-term-after-a-known-one", [14, 37], proven(new, entries, [1, 4]), base=both, known="first", terms=both["terms"][1:])
    add("second-term-that-only-a-quote-names", [14, 31], NOT_YOU, "The record is the right one, and yet nothing here proves it.", base=both, quoted=digest(new), terms=[{**both["terms"][1], "proof": None}])
    others = [name("false %d" % i) for i in range(4)]
    false = book_record(book=BOOK, previous=BOOK, term="1", issuer=others[0], writers=others[:2], members=sorted(others), enter_by=at(13), nonce="false")
    lie = head([E0], R0, at(9, 1), writer=others[0], term=1)
    for what, known in (("false-group-in-a-quote", None), ("false-group-in-a-quote-of-a-known-book", "first")):
        add(what, [14, 31], NOT_YOU, "A seller names a trusted book and a group of its own.", known=known, quoted=digest(false), terms=[{"record": false, "consents": consents(false), "proof": None}],
            head={"turn": None, "checkpoint": lie, "cosigns": all_say(others[:3], "checkpoint", lie)}, entries=[{"entry": E0, "tiles": path(DAY_NAMES[:1], 0)}])
    add("second-term-without-the-first", [14], MISSING, base=both, terms=both["terms"][1:])
    early = head(DAY[:3], R2, at(12, 31), term=1)
    add("second-term-with-a-head-before-it", [14, 21], WRONG, base=both, head={"turn": None, "checkpoint": early, "cosigns": all_say((A, C, NEW), "checkpoint", early)}, entries=good["entries"])
    add("second-term-without-proof", [14, 20], NOT_YOU, base=both, terms__1__proof=None)
    add("second-term-confirmed-by-the-old-members", [14, 21], NOT_YOU, "Member d left with the first term.", base=both, head__cosigns=all_say((A, C, D), "checkpoint", present))
    add("second-term-names-another-first-one", [14, 20], WRONG, base=both, terms__1=changed(previous=name("x")))
    add("second-term-that-nobody-accepted", [14], NOT_YOU, "The certificate names the right book and gives no proof for the record.", base=both, terms=[{**both["terms"][1], "proof": None}])
    add("certificate-names-another-book", [14], WRONG, book=name("x"))
    at_the_change = head(entries[:4], R2_AT_NOON, at(12, 1), term=1)
    add("second-term-has-entered-nothing-yet", [14, 21], proven(new, entries[:4], [1]), base=both, head={"turn": None, "checkpoint": at_the_change, "cosigns": all_say((A, C, NEW), "checkpoint", at_the_change)}, entries=[{"entry": E1, "tiles": path(names[:4], 1)}])
    add("second-term-entered-too-late", [14, 20], NOT_NOW, base=both, terms__1=changed(enter_by=at(12)))
    four_cosigns = all_say((A, B, C, D), "checkpoint", ending["checkpoint"])
    both_four = copy.deepcopy(both)
    both_four["terms"][1]["proof"]["head"]["cosigns"] = four_cosigns
    cases.append(case("one-statement-not-accepted", [14, 21], proven(new, entries, [1, 4]), "Three of four statements still count.", certificate=both_four, accepted=BOOK, known=None, not_accepted=[digest(four_cosigns[3])]))
    cases.append(case("two-statements-not-accepted", [14, 21], NOT_YOU, "Only two statements still count, below the quorum of three.", certificate=both_four, accepted=BOOK, known=None, not_accepted=[digest(four_cosigns[2]), digest(four_cosigns[3])]))
    stranger_stmt = say(STRANGER, "checkpoint", ending["checkpoint"])
    with_stranger = copy.deepcopy(both_four)
    with_stranger["terms"][1]["proof"]["head"]["cosigns"].append(stranger_stmt)
    cases.append(case("stranger-among-not-accepted-statements", [14], NOT_YOU, "A stranger is refused even when its statement is also not accepted.", certificate=with_stranger, accepted=BOOK, known=None, not_accepted=[digest(four_cosigns[3]), digest(stranger_stmt)]))
    t_end = turn(DAY[:3], at(11, 50), epoch=1, writer=B, covered=at(11, 1))
    turn_cosigns = all_say((B, C, D), "turn", t_end)
    last_e1 = head(entries[:4], R2_AT_NOON, at(12, 1), epoch=1, writer=B)
    both_e1 = copy.deepcopy(both)
    both_e1["terms"][1]["proof"]["head"] = {"turn": {"record": t_end, "cosigns": turn_cosigns}, "checkpoint": last_e1, "cosigns": all_say((A, B, C), "checkpoint", last_e1)}
    cases.append(case("writer-and-turn-not-accepted", [9, 14, 15], proven(new, entries, [1, 4]), "A quorum of accepted checkpoint statements proves the checkpoint, its writer and its epoch without the keys of the writer or the turn.",
                      certificate=both_e1, accepted=BOOK, known=None, not_accepted=[digest(last_e1), digest(t_end)] + [digest(c) for c in turn_cosigns]))
    last_later = head(entries[:4], R2_AT_NOON, at(12, 2))
    split = copy.deepcopy(both)
    split["terms"][1]["proof"]["head"]["cosigns"] = all_say((A, B), "checkpoint", ending["checkpoint"]) + all_say((C, D), "checkpoint", last_later)
    cases.append(case("two-statements-for-each-of-two-checkpoints", [14, 21], WRONG, "Two statements are for a later checkpoint with the same history.", certificate=split, accepted=BOOK, known=None))
    half = copy.deepcopy(both)
    half["terms"][1]["proof"]["head"]["cosigns"] = all_say((A, B), "checkpoint", ending["checkpoint"])
    cases.append(case("two-statements-for-one-checkpoint", [14, 21], NOT_YOU, certificate=half, accepted=BOOK, known=None))
    cases.append(case("consent-not-accepted-now", [1, 14], proven(new, entries, [1, 4]), "A consent signed with a replaced or forked identity key still counts.", certificate=both, accepted=BOOK, known=None, not_accepted=[digest(both["terms"][0]["consents"][2])]))
    agreed_members = [name("agreed %d" % i) for i in range(4)]
    agreed_book = book_record(book=BOOK, previous=BOOK, term="1", issuer=agreed_members[0], writers=agreed_members[:2], members=sorted(agreed_members), enter_by=at(13), nonce="agreed")
    agreed_head = head([E0], R0, at(9, 1), writer=agreed_members[0], term=1)
    cases.append(case("agreed-group-never-entered", [14, 20], NOT_YOU, "Every old and new member consented, yet no entry members entered the group.",
                      certificate={**good, "terms": good["terms"] + [{"record": agreed_book, "consents": consents(agreed_book) + consents(agreed_book, [A, B, C]), "proof": None}],
                                   "head": {"turn": None, "checkpoint": agreed_head, "cosigns": all_say(agreed_members[:3], "checkpoint", agreed_head)}, "entries": [{"entry": E0, "tiles": path(DAY_NAMES[:1], 0)}]}, accepted=BOOK, known=None))
    false_end = entry(3, "members", at(12), records=[digest(false)])
    false_proof = entered(false, false_end)
    false_head = head(DAY[:3] + [false_end], R2_AT_NOON, at(12, 2), writer=others[0], term=1)
    cases.append(case("invented-group-with-ended-old-keys", [14, 20], NOT_YOU, "Statements of a later term never prove the end of an earlier one.",
                      certificate={**good, "terms": good["terms"] + [false_proof], "head": {"turn": None, "checkpoint": false_head, "cosigns": all_say(others[:3], "checkpoint", false_head)},
                                   "entries": [{"entry": E0, "tiles": path([digest(e) for e in DAY[:3] + [false_end]], 0)}]},
                      accepted=BOOK, known=None, not_accepted=[digest(c) for c in false_proof["proof"]["head"]["cosigns"]]))
    cases.append(case("start-from-digest-of-second-term", [14, 26], proven(new, entries, [1, 4]), "The reader trusts the digest of term 1 from a source it trusts with the history.",
                      certificate={**both, "terms": []}, accepted=BOOK, known=new, trusted_term=digest(new)))
    cases.append(case("start-from-another-record-than-trusted", [14, 26], WRONG, certificate={**both, "terms": []}, accepted=BOOK, known=false, trusted_term=digest(new)))
    cases.append(case("false-group-from-a-timestamp-witness", [14, 26], NOT_YOU, "A witness accepted only for WIR-021 does not choose a later term.",
                      certificate={**good, "terms": [{"record": false, "consents": consents(false), "proof": None}], "head": {"turn": None, "checkpoint": lie, "cosigns": all_say(others[:3], "checkpoint", lie)},
                                   "entries": [{"entry": E0, "tiles": path(DAY_NAMES[:1], 0)}]}, accepted=BOOK, known=None, witnessed_term=digest(false)))
    # LDG-014, LDG-009, LDG-017, LDG-021: dead-writer takeover certificate and not_accepted statements
    end_turn = turn(entries[:4], at(12, 5), 1, B, at(11, 1))
    end_cp = head(entries[:4], R2_AT_NOON, at(12, 6), 1, B)
    end_head = {"turn": {"record": end_turn, "cosigns": all_say((B, C, D), "turn", end_turn)}, "checkpoint": end_cp, "cosigns": all_say((B, C, D), "checkpoint", end_cp)}
    by_successor = copy.deepcopy(both)
    by_successor["terms"][1]["proof"]["head"] = end_head
    add("second-term-completed-by-successor", [14, 17, 21], proven(new, entries, [1, 4]), "Successor b covered the unchanged end of term 0 in epoch 1 to certify term 1.", base=by_successor)
    of_four = copy.deepcopy(late)
    of_four["head"]["turn"]["cosigns"] = all_say((A, B, C, D), "turn", second)
    cases.append(case("turn-statement-that-cannot-be-checked", [14], proven(FIRST, DAY[:2] + [e2], [2]), "The reader does not know the signature suite of one of four statements turn. The other three are a quorum.",
                      certificate=of_four, accepted=BOOK, known=None, not_checked=[digest(of_four["head"]["turn"]["cosigns"][3])]))
    cases.append(case("too-few-turn-statements-can-be-checked", [14], NOT_YOU, "The reader can check only two of four statements turn, below the quorum of three.",
                      certificate=of_four, accepted=BOOK, known=None, not_checked=[digest(c) for c in of_four["head"]["turn"]["cosigns"][2:]]))
    late_turn_digests = [digest(late["head"]["checkpoint"]), digest(second)] + [digest(c) for c in late["head"]["turn"]["cosigns"]]
    cases.append(case("head-with-revoked-writer-and-turn-statements", [9, 14], proven(FIRST, DAY[:2] + [e2], [2]),
                      "Checkpoint statements count now; ended keys of the writer and earlier turn statements do not invalidate the certificate.", certificate=late, accepted=BOOK, known=None, not_accepted=late_turn_digests))
    cases.append(case("head-with-too-few-counted-checkpoints", [14], NOT_YOU, "One of the three checkpoint statements is not accepted now, leaving fewer than quorum.",
                      certificate=late, accepted=BOOK, known=None, not_accepted=[digest(late["head"]["cosigns"][0])]))
    with_signatures, records = _signed_certificates()
    cases += _rescue_certificates() + with_signatures
    write("certificates", "Whether a certificate proves its entries. accepted is the name of the book that the reader trusts, and known names the newest book record that it has confirmed, or is null. quoted is the term_record of a quote. "
          "not_accepted has the digests of statements that the reader cannot accept now, and not_checked those of statements whose signature it cannot check, for example in an unknown suite. "
          "expect has the digest of the present book record, the history of the head and the positions that are proven. Where identities is given, the signatures are real and at is the clock of the reader. certificate, identities and delegations then name records.", cases, {"first": FIRST, **records})


SEEN, YES, TURN = {"statement": "seen"}, {"statement": "checkpoint"}, {"statement": "turn"}


def _rescue_certificates():
    """LDG-014 with LDG-061: the proof of a term that began by rescue."""
    record, cases = rescued(G_LINE, at(11, 1)), []
    proof, whole = rescue_proof(record, G_LINE), {"term_record": digest(record), "size": "4", "root": place(G_LINE + [G_NEXT])["root"], "entries": ["3"]}
    shown = lambda old, enough, warns: {"rescued": [{"term": "1", "old_members": old, "cheating_old_members_enough": enough, "warns": warns}]}
    proven = {**whole, **shown(2, 1, True)}

    def add(what, rules, expect, note=None, record=record, proof=proof, **k):
        more = {m: k.pop(m) for m in ("working", "not_accepted") if m in k}
        cases.append(case(what, [14, 61, *rules], expect, note, certificate=after_rescue(record, proof, **k), accepted=GB, known=None, **more))
    add("term-that-began-by-rescue", [2], proven, "Quorum was 3 of 4. One cheating old member would be enough for a second history, so software shows this and asks its user once.")
    first, second = proof["old_cosigns"]
    add("old-members-know-different-epochs", [9, 60], proven,
        "Each old member states the highest valid epoch it knows. The rescue record and history agree.",
        proof={**proof, "old_cosigns": [first, {**second, "epoch": "2"}]})
    add("one-old-member-is-still-one-in-two-epochs", [9, 60], NOT_YOU,
        "Two statements of the same member do not supply the other member.",
        proof={**proof, "old_cosigns": [first, {**first, "epoch": "2"}]})
    third = rescued(G_LINE, at(11, 1), (A, C, D))
    add("rescue-with-three-old-members", [2], {**whole, "term_record": digest(third), **shown(3, 2, False)}, "Two would have to cheat, as many as in an ordinary term.", record=third, proof=rescue_proof(third, G_LINE, (A, C, D)))
    other = rescued(G_LINE, at(11, 1), nonce="rescue-x")
    add("rescue-with-statements-about-another-record", [60], WRONG, proof={**proof, "old_cosigns": for_rescue("stop", other, G_LINE, (A, C))})
    add("rescue-with-one-old-member-too-many", [60], WRONG, "The record names a and c only.", proof={**proof, "old_cosigns": for_rescue("stop", record, G_LINE, (A, C, D))})
    add("rescue-with-one-old-member-twice", [60], NOT_YOU, proof={**proof, "old_cosigns": for_rescue("stop", record, G_LINE, (A, A))})
    add("rescue-with-one-old-member-too-few", [60], NOT_YOU, "The record names a, c and d.", record=third, proof=rescue_proof(third, G_LINE))
    add("rescue-from-another-history", [60], WRONG, proof={**proof, "old_cosigns": for_rescue("stop", record, G_LINE[:2], (A, C))})
    add("rescue-with-a-stranger-among-the-old-members", [60], NOT_YOU, proof={**proof, "old_cosigns": for_rescue("stop", record, G_LINE, (A, STRANGER))})
    add("rescue-with-a-stranger-among-the-standby-members", [], NOT_YOU, proof={**proof, "standby_cosigns": for_rescue("rescue", record, G_LINE, (*RESERVE[:2], STRANGER), ROUND)})
    few = rescued(G_LINE, at(11, 1), (A,))
    add("rescue-by-one-old-member", [60], FORM, "The smallest book needs two.", record=few, proof={**proof, "old_cosigns": for_rescue("stop", few, G_LINE, (A,))})
    add("rescue-with-too-few-standby-members", [], NOT_YOU, "One of them signed twice.", proof={**proof, "standby_cosigns": for_rescue("rescue", record, G_LINE, (*RESERVE[:2], RESERVE[1]), ROUND)})
    add("rescue-with-standby-members-of-two-rounds", [], NOT_YOU, proof={**proof, "standby_cosigns": for_rescue("rescue", record, G_LINE, RESERVE[:2], ROUND) + for_rescue("rescue", record, G_LINE, RESERVE[2:3], ROUND + 1)})
    add("rescue-with-statements-seen-only", [], WRONG, proof={**proof, "standby_cosigns": for_rescue("rescue-seen", record, G_LINE, RESERVE[:3], ROUND)})
    add("rescue-with-a-working-key-for-stop", [9, 60], NOT_YOU, working=[digest(proof["old_cosigns"][1])])
    add("rescue-with-a-working-key-for-rescue", [9], NOT_YOU, working=[digest(proof["standby_cosigns"][1])])
    add("rescue-with-a-working-key-for-a-consent", [59], NOT_YOU, working=[digest(consents(record)[0])])
    add("rescue-with-a-replaced-key", [21], NOT_YOU, "The old member has to sign its statement again with its present identity key.", not_accepted=[digest(proof["old_cosigns"][0])])
    add("rescue-with-a-statement-of-a-fourth-standby-member", [21], proven, "Three others still count.", proof=rescue_proof(record, G_LINE, standby=RESERVE[:4]), not_accepted=[digest(for_rescue("rescue", record, G_LINE, RESERVE[1:2], ROUND)[0])])
    for what, change in (("adds-a-stranger", {"members": sorted([A, C, RESERVE[0], STRANGER])}), ("changes-the-rules", {"rules": {**RULES, "entries_per_day": 2000}})):
        changed = rescued(G_LINE, at(11, 1), **change)
        add("rescue-that-" + what, [], NOT_YOU, record=changed, proof=rescue_proof(changed, G_LINE), who=(A, C, changed["members"][0]))
    add("rescue-without-a-consent", [1], NOT_YOU, "The second new member did not agree, and somebody else did.", agreed=consents(record, [C, RESERVE[0], STRANGER]))
    spare = book_record(standby=RESERVE, standby_quorum=4, replace_seconds=604800, rescue_seconds=259200, nonce="spare")
    promoted = book_record(book=digest(spare), previous=digest(spare), term="1", members=sorted([A, B, C, RESERVE[0]]), standby=RESERVE[1:], standby_quorum=4, replace_seconds=604800, rescue_seconds=259200, enter_by=at(13), issued_at=at(11, 30), nonce="spare-2")
    line = [{**e, "book": digest(spare)} for e in DAY[:3]]
    line += [entry(3, "members", at(12), digest(spare), records=[digest(promoted)])]
    last, now = (head(line, R2_AT_NOON, at(12, minute), term=term, book=digest(spare)) for minute, term in ((1, 0), (6, 1)))
    few = consents(promoted, [B, C, RESERVE[0]])
    short = {"type": "wwap.certificate", "version": 1, "book": digest(spare), "terms": [{"record": spare, "consents": consents(spare), "proof": None}, {"record": promoted, "consents": few, "proof": {
        "head": {"turn": None, "checkpoint": last, "cosigns": all_say((A, B, C), "checkpoint", last)}, "entry": line[3], "tiles": path([digest(e) for e in line], 3)}}],
        "head": {"turn": None, "checkpoint": now, "cosigns": all_say((A, B, RESERVE[0]), "checkpoint", now)}, "entries": []}
    small = {"term_record": digest(promoted), "size": "4", "root": last["root"], "entries": []}
    cases.append(case("light-replacement-with-working-keys", [14, 59], small, "The standby members that stay did not agree again.", certificate=short, accepted=digest(spare), known=None, working=[digest(promoted), *map(digest, few)]))
    cases.append(case("first-record-with-a-working-key", [1, 14], NOT_YOU, certificate=short, accepted=digest(spare), known=None, working=[digest(consents(spare)[0])]))
    cases.append(case("light-replacement-without-the-promoted-member", [14, 59], NOT_YOU, certificate={**short, "terms": [short["terms"][0], {**short["terms"][1], "consents": consents(promoted, [B, C, RESERVE[1]])}]}, accepted=digest(spare), known=None))
    ended_by = lambda agreed: {**short, "terms": [short["terms"][0], {"record": promoted, "consents": agreed, "proof": {"old_cosigns": for_rescue("stop", promoted, line, (A, C)), "standby_cosigns": for_rescue("rescue", promoted, line, RESERVE[1:5], ROUND), "entry": line[3], "tiles": path([digest(e) for e in line], 3)}}]}
    cases.append(case("rescue-that-completes-a-light-replacement", [14, 59, 60], {**small, **shown(2, 1, True)}, "The consents and the keys of LDG-059 are enough here too.", certificate=ended_by(few), accepted=digest(spare), known=None, working=[digest(promoted), *map(digest, few)]))
    cases.append(case("rescue-of-a-light-replacement-with-too-few-consents", [14, 59, 60], NOT_YOU, "Only a and c of the four members agreed, and a standby member that nobody asked.", certificate=ended_by(consents(promoted, [C, *RESERVE[:2]])), accepted=digest(spare), known=None))
    planned, end = planned_change()
    done, complete = G_LINE + [end], lambda **k: rescue_proof(planned, G_LINE + [end], planned=True, **k)
    by_plan = {"record": planned, "line": done, "who": (A, C, NEW)}
    finished = {**whole, "term_record": digest(planned), "size": "5", "root": place(done + [{**G_NEXT, "position": "4"}])["root"], "entries": ["4"]}
    add("rescue-that-completes-a-planned-change", [20, 60], {**finished, **shown(2, 1, True)}, "The record itself says nothing about a rescue. Its proof does.", proof=complete(), **by_plan)
    add("rescue-of-a-planned-change-without-its-entry", [20, 60], WRONG, proof={**complete(), "entry": None, "tiles": None}, **by_plan)
    add("rescue-of-a-planned-change-by-one-old-member", [60], NOT_YOU, proof=complete(old=(A, A)), **by_plan)
    add("rescue-with-another-record-than-the-planned-one", [60], WRONG, proof={**rescue_proof(record, done, planned=True)}, line=done)
    return cases


def _signed_certificates():
    """LDG-059 with real signatures: a light replacement that only working keys signed. Returns the cases and their records."""
    engine, keys = SLHDSA("slh-dsa-shake-128f"), {}

    def signed(record, who):
        if who not in keys:
            seed = hashlib.shake_256(b"WWAP PUBLIC TEST KEY " + who.encode()).digest(3 * engine.n)
            public, secret = engine.keypair(*(seed[i * engine.n:(i + 1) * engine.n] for i in range(3)))
            keys[who] = {"suite": "slh-dsa-shake-128f", "key_id": key_id("slh-dsa-shake-128f", public), "public_key": b64(public)}, secret
        entry_, secret = keys[who]
        return {**record, "signatures": [{"suite": entry_["suite"], "key_id": entry_["key_id"], "value": b64(engine.sign(signed_bytes(record), secret))}]} if record else entry_

    records, me, ident = {}, {}, lambda text: b64(raw(name(text))[:16])
    for x in ("a", "b", "c", "standby"):
        records["identity-" + x] = signed({"type": "wwap.identity", "version": 1, "sequence": "0", "identity": None, "previous": None, "keys": [signed(None, "ledger root " + x)], "threshold": 1, "next": None, "nonce": ident(x), "issued_at": "2026-12-01T00:00:00Z"}, "ledger root " + x)
        me[x] = digest(records["identity-" + x])
    delegate = lambda x, purposes: signed({"type": "wwap.delegation", "version": 1, "delegation_id": ident("delegation " + x), "identity": me[x], "identity_sequence": "0", "key": signed(None, "ledger working " + x), "purposes": purposes, "limits": [],
                                           "not_before": "2027-02-01T00:00:00Z", "expires_at": "2027-06-01T00:00:00Z"}, "ledger root " + x)
    for x in ("a", "b", "c", "standby"):
        records["delegation-" + x] = delegate(x, ["cosign", "write-book"] if x == "a" else ["cosign"])
    records["delegation-for-another-purpose"] = delegate("standby", ["serve"])
    a, b, c, promoted = me.values()
    others = sorted([promoted, *RESERVE[:4]])
    numbers = dict(standby_quorum=3, replace_seconds=604800, rescue_seconds=259200, writers=[a, b], issuer=a)
    old = records["signed-first"] = book_record(members=sorted([a, b, c, D]), standby=others, nonce="signed", **numbers)
    by = lambda x, record: signed(without(record, "signatures"), "ledger working " + x)
    of = {v: k for k, v in me.items()}
    new = by("a", book_record(book=digest(old), previous=digest(old), term="1", members=sorted([a, b, c, promoted]), standby=[x for x in others if x != promoted], enter_by=at(13), issued_at=at(11, 30), nonce="signed-2", **numbers))
    line = [{**E0, "book": digest(old)}, entry(1, "members", at(12), digest(old), records=[digest(new)])]
    seals = []
    for minute, term in ((1, 0), (6, 1)):
        checkpoint = by("a", head(line, R0, at(12, minute), term=term, writer=a, book=digest(old)))
        seals.append({"turn": None, "checkpoint": checkpoint, "cosigns": [by(of[x], say(x, "checkpoint", checkpoint)) for x in (a, b, c)]})
    records["signed-certificate"] = {"type": "wwap.certificate", "version": 1, "book": digest(old), "terms": [{"record": new, "consents": [by(of[x["issuer"]], x) for x in consents(new, [b, c, promoted])],
                                     "proof": {"head": seals[0], "entry": line[1], "tiles": path([digest(e) for e in line], 1)}}], "head": seals[1], "entries": []}
    who = ["a", "b", "c", "standby"]
    given = dict(certificate="signed-certificate", accepted=digest(old), known="signed-first", at=at(13), identities=["identity-" + x for x in who])
    return [case("light-replacement-signed-with-working-keys", [14, 59], {"term_record": digest(new), "size": "2", "root": place(line)["root"], "entries": []}, "The delegations have the purposes write-book and cosign.", **given, delegations=["delegation-" + x for x in who]),
            case("light-replacement-signed-with-a-working-key-for-another-purpose", [14, 59], NOT_YOU, "The key of the promoted member has the purpose serve alone.", **given, delegations=[*("delegation-" + x for x in who[:3]), "delegation-for-another-purpose"])], records


def behind(covered=None, *, confirmed=None, accepted_turn=None, entries=(), papers=None,
           covering=(A, B, D), seeing=(A, C, D)):
    """The evidence returned by the member when the requested history is behind."""
    return {**NOT_NOW, "sends": {
        "covered": {"checkpoint": covered, "cosigns": all_say(covering, "checkpoint", covered)} if covered else None,
        "turn": {"record": accepted_turn, "cosigns": all_say(covering, "turn", accepted_turn)} if accepted_turn else None,
        "confirmed": {"checkpoint": confirmed, "cosigns": all_say(seeing, "seen", confirmed)} if confirmed else None,
        "entries": list(entries),
        "papers": papers or {},
    }}


def members():
    """Member c is asked. a writes, b can follow."""
    records, cases = {"book": FIRST, "e0": E0, "e1": E1, "e2": E2, **PAPERS}, []
    other = {**E1, "nonce": "other", "postings": postings((BUYER, "free", -1300), (BUYER, "held", 1300))}
    other_rows = [balance(BUYER, "free", 3700), balance(BUYER, "held", 1300)] + R1[2:]
    c1, c2, c2x, c3 = head(DAY[:1], R0, at(9, 1)), head(DAY[:2], R1, at(10, 1)), head([E0, other], other_rows, at(10, 1)), head(DAY[:3], R2, at(11, 1))
    t1 = turn(DAY[:2], at(10, 20), covered=at(9, 1))
    records.update(other=other, c1=c1, c2=c2, c2x=c2x, c3=c3, t1=t1)
    full = lambda x: records[x] if isinstance(x, str) else x
    now = lambda n: {"confirmed": str(n)}
    look = lambda c, when, entries, expect: {"do": "checkpoint", "checkpoint": c, "at": when, "entries": entries, "expect": expect}
    show = lambda c, who, expect: {"do": "show", "checkpoint": c, "cosigns": all_say(who, "seen", full(c)), "expect": expect}
    cover = lambda c, size: {"do": "cover", "checkpoint": c, "cosigns": all_say((A, B, D), "checkpoint", full(c)), "expect": now(size)}
    turned = lambda t, expect, entries=(), who=(A, B, D): {"do": "turned", "turn": t, "cosigns": all_say(who, "turn", full(t)), "entries": list(entries), "expect": expect}

    def ask(t, when, expect, entries=(), passed=None, fault=None, signed=None, proof=(), **more):
        return {"do": "ask-turn", "turn": t, "at": when, "entries": list(entries), "passed": passed, "contradiction": fault, "signed_by": signed or [full(t)["writer"]], "proof": list(proof), **more, "expect": expect}

    def shown(c, who=(A, B, D), statement="seen"):
        return all_say(who, statement, full(c))

    def add(what, rules, steps, note=None):
        cases.append(story(what, rules, steps, note, member=C, book="book"))
    begin = [look("c1", at(9, 1), ["e0"], SEEN), show("c1", (A, B, C), YES), cover("c1", 1)]
    both = begin + [look("c2", at(10, 1), ["e1"], SEEN), show("c2", (A, C, D), YES)]
    add("two-steps", [10, 12, 40], both + [cover("c2", 2), look("c3", at(11, 1), ["e2"], SEEN)])
    add("what-did-not-fit-comes-in-another-copy", [10, 36], [{**look("c2", at(10, 1), ["e0", "e1"], MISSING), "papers": ["from-bank"]}, {**look("c2", at(10, 1), [], SEEN), "papers": ["order"]}], "The first message had no room for the order. The member keeps what came with it.")
    add("order-arrives-before-checkpoint-entries", [10, 36], [
        {**look("c2", at(10, 1), [], MISSING), "papers": ["order"]},
        {**look("c2", at(10, 1), ["e0", "e1"], SEEN), "papers": ["from-bank"]}],
        "The copy with the order arrived first. Together the two copies suffice.")
    add("order-arrives-before-turn-entries", [16, 36], [{**begin[0], "papers": ["from-bank"]}, *begin[1:],
        ask("t1", at(10, 20), MISSING, proof=shown("c2"), papers=["order"]),
        ask("t1", at(10, 20), TURN, ["e1"], proof=shown("c2"), papers=[])],
        "The member keeps the order even when it still lacks the entry of the start.")
    a, b, d = shown("c2")
    add("turn-statements-before-entries", [16, 36], begin + [
        ask("t1", at(10, 20), MISSING, proof=[a, b]),
        ask("t1", at(10, 20), TURN, ["e1"])],
        "The first copy proved the start. The second supplies the entry.")
    add("turn-statements-in-several-copies", [16, 36], begin + [
        ask("t1", at(10, 20), MISSING, ["e1"], proof=[a]),
        ask("t1", at(10, 20), MISSING, proof=[a]),
        ask("t1", at(10, 20), TURN, proof=[b])],
        "Two distinct members gave seen for the same history. A repeated statement counts once.")
    add("turn-statements-are-checked-again", [9, 16, 36], begin + [
        ask("t1", at(10, 20), MISSING, ["e1"], proof=[a]),
        ask("t1", at(10, 20), MISSING, proof=[b], not_accepted=[digest(a)]),
        ask("t1", at(10, 20), TURN, proof=[d], not_accepted=[digest(a)])],
        "A no longer counts when B arrives. B and D suffice.")
    elsewhere = {**FROM_BANK, "book": digest(book_record(nonce="other-book"))}
    add("conflicting-witness-record-before-the-entry", [10, 12, 36, 53], [
        {**look("c1", at(9, 1), [], MISSING), "papers": [elsewhere]},
        {**look("c1", at(9, 1), ["e0"], NOT_YOU), "papers": ["from-bank"]},
        cover("c1", 0),
        {**look("c1", at(9, 1), ["e0"], SEEN), "papers": []}],
        "The same witness named two books for one payment. A member refuses a new entry on that evidence. Once covered, it must check and keep the entry.")
    waiting = {**E0, "postings": postings((BUYER, "held", 5000), ("reversible", "held", -5000))}
    held = head([waiting], [balance(BUYER, "held", 5000), balance("reversible", "held", -5000), name_row(BANK, 0)], at(9, 1))
    add("covered-payment-waits-without-a-local-return", [10, 12, 54], [
        look(held, at(9, 1), [waiting], NOT_YOU), cover(held, 0), look(held, at(9, 1), [waiting], SEEN)],
        "The member has not heard of a return. Once the entry is covered, this cannot rule out that another member knew of one.")
    add("covered-payment-needs-its-record", [10, 12, 54], [
        cover("c1", 0), {**look("c1", at(9, 1), ["e0"], MISSING), "papers": []},
        {**look("c1", at(9, 1), [], SEEN), "papers": ["from-bank"]}],
        "Even a covered entry needs its payment record before a member can check the amount.")
    extra = {**E0, "postings": postings((BUYER, "free", 5001), ("own", "free", -5001))}
    too_much = head([extra], [balance(BUYER, "free", 5001), balance("own", "free", -5001), name_row(BANK, 0)], at(9, 1))
    add("covered-payment-keeps-its-amount", [10, 12, 54], [
        cover(too_much, 0), look(too_much, at(9, 1), [extra], NOT_YOU)],
        "The checkpoint agrees with the entry but the witness stated 5,000. Coverage cannot justify the extra unit.")
    add("same-message-again", [10, 36, 40], both + [look("c2", at(10, 1), ["e1"], SEEN), show("c2", (A, C, D), YES)])
    add("too-few-have-seen-it", [40], begin + [look("c2", at(10, 1), ["e1"], SEEN), show("c2", (A, C), MISSING), show("c2", (A, C, STRANGER), MISSING), show("c2", (A, B, C), YES)])
    add("shown-without-checking", [40], begin + [show("c2", (A, B, D), MISSING)])
    mixed = lambda who, statement, c: {**show("c2", (C,), MISSING), "cosigns": all_say((C,), "seen", c2) + all_say(who, statement, c)}
    add("statements-about-something-else", [40], begin + [look("c2", at(10, 1), ["e1"], SEEN), mixed((A, D), "seen", c1), mixed((A, D), "checkpoint", c2)])
    add("last-entry-is-missing", [10], begin + [look("c3", at(11, 1), ["e1"], MISSING)])
    add("own-statement-is-missing", [40], begin + [look("c2", at(10, 1), ["e1"], SEEN), show("c2", (A, B, D), MISSING)])
    add("writer-contradicts-itself", [8, 10], begin + [look("c2", at(10, 1), ["e1"], SEEN), look("c2x", at(10, 1), ["other"], CONFLICT), show("c2x", (A, B, D), MISSING)],
        "Member c has only seen the first of the two, and keeps to it in this epoch.")
    add("entries-are-missing", [10], [look("c2", at(10, 1), ["e1"], MISSING), look("c1", at(9, 1), [], MISSING)])
    missed = begin + [look("c2", at(10, 1), [], MISSING), cover("c2", 1)]
    add("missed-one-checkpoint", [10], missed + [look("c3", at(11, 1), ["e2"], MISSING), look("c3", at(11, 1), ["e1", "e2"], SEEN)], "Entry 1 is older than the covered checkpoint of 10:01, but final.")
    add("contradicts-a-covered-one", [10, 12], missed + [look(head([E0, other, E2], other_rows, at(11, 1)), at(11, 1), ["other", "e2"], CONFLICT)])
    add("longer-one-contradicts-what-was-seen", [10], begin + [look("c2", at(10, 1), ["e1"], SEEN), look(head([E0, other, E2], other_rows, at(11, 1)), at(11, 1), ["other", "e2"], CONFLICT)])
    add("shorter-than-a-covered-one", [10], begin + [cover("c3", 1), look("c2", at(10, 1), ["e1"], NOT_NOW)])
    add("another-book", [10], begin + [look({**c2, "book": name("x")}, at(10, 1), ["e1"], WRONG)])
    add("another-history-of-the-same-size", [10], both + [look("c2x", at(10, 1), [], CONFLICT)], "The entries are not needed to see this.")
    add("entries-give-another-root", [10], begin + [look("c2", at(10, 1), ["other"], WRONG)])
    add("wrong-state", [7, 10], begin + [look({**c2, "state": state(R0)}, at(10, 1), ["e1"], WRONG)])
    add("not-the-writer", [10], begin + [look({**c2, "writer": B}, at(10, 1), ["e1"], NOT_YOU)])
    add("epoch-not-known", [10], begin + [look({**c2, "epoch": "1", "writer": B}, at(10, 1), ["e1"], MISSING)])
    add("term-not-known", [10], begin + [look({**c2, "term": "1"}, at(10, 1), ["e1"], MISSING)])
    add("clock", [10], begin + [look("c2", at(10, 6, 1), ["e1"], NOT_NOW), look("c2", at(10, 6), ["e1"], SEEN)])
    add("shorter-than-confirmed", [10], both + [look(head(DAY[:1], R0, at(10, 2)), at(10, 2), [], NOT_NOW), look("c1", at(10, 2), [], SEEN)], "The first one is new. To the second one the member answers what it answered before.")
    early = {**E1, "recorded_at": at(9, 0, 30), "names": [called(SCOPE)], "spent": [], "results": []}
    early_rows = [r for r in R1 if r is not SPENT_ROW and r.get("name") != QUOTE]
    add("recorded-before-the-covered-checkpoint", [10], begin + [look(head([E0, early], early_rows, at(9, 2)), at(9, 2), [early], NOT_NOW)])
    future = {**early, "recorded_at": at(9, 3)}
    risky = paid_in("outside:bank/1/17", FRIEND, 10, until=at(9, day=20))
    records["risky"] = risky
    lent = outside_step(2, at(11), [risky], [(risky["name"], None)], [("reversible", "free", -10), (FRIEND, "free", 10)])
    lent_rows = [balance(FRIEND, "free", 10), balance("reversible", "free", -10), name_row(risky["name"], 2)] + [r for r in R1 if r.get("name") != SCOPE] + [name_row(SCOPE, 1)]
    states = lambda line, rows, *shown: {**head(line, rows, at(11, 1)), **({"extensions": {"outside/1": [{**EUR, "reversible": a, "missing": b} for a, b in shown]}} if shown else {})}
    with_risk = lambda *shown: states(DAY[:2] + [lent], lent_rows, *shown)
    add("checkpoint-shows-the-risk", [10, 56], both + [cover("c2", 2), look(with_risk(), at(11, 1), [lent], WRONG), look(with_risk(("9", "0")), at(11, 1), [lent], WRONG), look(with_risk(("10", "0")), at(11, 1), [lent], SEEN)],
        "The writer hides that 10 can still be taken back, then states 9. The member refuses both.")
    add("checkpoint-shows-a-risk-that-is-none", [10, 56], both + [cover("c2", 2), look(states(DAY[:3], R2, ("0", "0")), at(11, 1), ["e2"], WRONG), look("c3", at(11, 1), ["e2"], SEEN)])
    add("recorded-after-its-checkpoint", [10], begin + [look(head([E0, future], early_rows, at(9, 2)), at(9, 2), [future], NOT_NOW)])
    checkpoint_of = lambda line, rows, when, *more: head(line, rows, when, *more)
    refuses = {"error": "IDENTITY_FORKED"}
    next_one = entry(2, "turn", at(10, 21), records=[digest(t1)], since=at(9, 1), names=[called("pause")])
    for what, steps, note in (
            ("fork-that-only-this-member-knows", [ask("t1", at(10, 20), MISSING, ["e1"]), ask("t1", at(10, 20), TURN, ["e1"], proof=shown("c2")), turned("t1", now(2)),
                                                  look(head(DAY[:2] + [next_one], R1 + [name_row("pause", 2)], at(10, 21), 1, B), at(10, 21), [next_one], SEEN)], "The other members have confirmed the order. In the start of a turn it stops nothing."),
            ("covered-in-spite-of-a-fork", [cover("c2", 1), look("c3", at(11, 1), ["e1", "e2"], SEEN)], "The order is final. If member c refused everything after it, the book would have lost this member.")):
        cases.append(story(what, [10, 16], begin + [look("c2", at(10, 1), ["e1"], refuses)] + steps, note, member=C, book="book", forked=[BUYER]))
    add("signed-record-is-missing", [10], begin + [look(checkpoint_of([E0, {**E1, "records": [name("nobody has it")]}], R1, at(10, 1)), at(10, 1), [{**E1, "records": [name("nobody has it")]}], MISSING)])
    add("by-somebody-who-did-not-sign", [3, 10], begin + [look(checkpoint_of([E0, {**E1, "by": FRIEND}], R1, at(10, 1)), at(10, 1), [{**E1, "by": FRIEND}], NOT_YOU)])
    later = lambda position, when, since: entry(position, "post", when, records=[digest(FROM_CASH)], names=by_name(called("pause"), called(CASH)), since=since, postings=E3["postings"])
    known_late, late_rows = later(2, at(10, 30), at(9, 1)), [balance(BUYER, "free", 3800), balance(BUYER, "held", 1200), balance(FRIEND, "free", 100), balance("own", "free", -5100)] + R1[3:] + [name_row(CASH, 2), name_row("pause", 2)]
    c3_late = checkpoint_of(DAY[:2] + [known_late], late_rows, at(10, 31))
    add("covered-after-the-entry-was-made", [10, 19], both + [cover("c2", 2), look(c3_late, at(10, 31), [known_late], SEEN)],
        "The writer did not know yet that the checkpoint of 10:01 was covered, and states the pause since the one of 09:01.")
    keeps = turn(DAY[:2] + [known_late], at(11, 20), covered=at(10, 1))
    goes_on = entry(3, "turn", at(11, 21), records=[digest(keeps)], since=at(10, 30), names=[called("pause", "2")])
    add("start-keeps-an-entry-of-another-pause", [10, 16, 19], both + [cover("c2", 2), ask(keeps, at(11, 20), TURN, [known_late], proof=shown(c3_late)), turned(keeps, now(3)),
                                                                       look(head(DAY[:2] + [known_late, goes_on], late_rows[:-1] + [name_row("pause", 3)], at(11, 21), 1, B), at(11, 21), [goes_on], SEEN)],
        "The entries of a proven start are not dated again.")
    add("silent-writer", [15, 16, 17], both + [ask("t1", at(10, 20), TURN), turned("t1", now(2)), look("c3", at(11, 1), ["e2"], ENDED)], "The last covered checkpoint is from 09:01, so the writer is silent from 10:11 on.")
    soon_silent = turn(DAY[:2], at(10, 10), covered=at(9, 1))
    add("not-silent-long-enough", [16], both + [ask(soon_silent, at(10, 10, 59), NOT_YOU), ask(soon_silent, at(10, 11), TURN)])
    again = [head(DAY[:1], R0, when) for when in (at(9, 30), at(10), at(10, 15))]
    add("checkpoints-that-nobody-covers", [16, 19], begin + [look(c, c["issued_at"], [], expect) for c, expect in zip(again, (SEEN, SEEN, NOT_NOW))] + [ask(turn(DAY[:1], at(10, 20), covered=at(9, 1)), at(10, 20), TURN)], "The writer shows its checkpoints to member c only.")
    left_out = turn(DAY[:2], at(10, 20), covered=at(10, 1))
    add("writer-leaves-out-a-record", [16], both + [cover("c2", 2), ask(left_out, at(10, 20), NOT_YOU), ask(left_out, at(10, 20), NOT_YOU, passed=at(10, 10, 1)), ask(left_out, at(10, 20), TURN, passed=at(10, 10))])
    for what, when, expect in (("states-long-pauses", at(15, 1, 1), TURN), ("states-pauses-of-6-hours", at(15, 1), NOT_YOU)):
        long_pause = later(1, when, at(9, 1))
        rows = [balance(BUYER, "free", 5000), balance(FRIEND, "free", 100), balance("own", "free", -5100), name_row(BANK, 0), name_row(CASH, 1), name_row("pause", 1)]
        paused_head = checkpoint_of([E0, long_pause], rows, at(15, 2))
        after_it = turn([E0, long_pause], at(15, 5), covered=at(15, 2))
        add("writer-" + what, [16, 19], begin + [look(paused_head, at(15, 2), [long_pause], SEEN), show(paused_head, (A, B, C), YES), {**cover("c1", 2), "checkpoint": paused_head, "cosigns": all_say((A, B, C), "checkpoint", paused_head)},
                                                 ask(after_it, at(15, 5), expect)])
    second = turn(DAY[:2], at(11, 20), covered=at(10, 1))
    by_b = turn(DAY[:1], at(15, 30), covered=at(9, 1))
    first = entry(1, "turn", at(15, 30, 30), records=[digest(by_b)], since=at(9, 1), names=[called("pause")])
    of_b = head([E0, first], R0 + [name_row("pause", 1)], at(15, 31), 1, B)
    add("pause-before-a-new-writer", [16, 19], begin + [turned(by_b, now(1)), look(of_b, at(15, 31), [first], SEEN), {**cover("c1", 1), "checkpoint": of_b, "cosigns": all_say((A, B, D), "checkpoint", of_b)},
                                                        ask(turn([E0, first], at(15, 40), 2, A, at(15, 31)), at(15, 40), NOT_YOU)], "The pause of more than 6 hours was the fault of the writer before.")
    add("nothing-below-a-promised-epoch", [10, 16], both + [cover("c2", 2), look("c3", at(11, 1), ["e2"], SEEN), ask(second, at(11, 20), TURN), show("c3", (A, C, D), ENDED), look(head(DAY[:3], R2, at(11, 20)), at(11, 20), [], ENDED)])
    add("same-replies-after-a-turn", [16, 36], both + [cover("c2", 2), look("c3", at(11, 1), ["e2"], SEEN), ask(second, at(11, 20), TURN), ask(second, at(11, 30), TURN), look("c3", at(11, 30), [], SEEN), show("c2", (A, C, D), YES),
                                                       turned(second, now(2)), look("c3", at(11, 30), [], SEEN)], "What a member said once, it says again. A new writer can need these statements for its start.")
    often = lambda n, when, expect, start=2, covered=at(10, 1): ask({**turn(DAY[:start], when, n, B, covered)}, when, expect)
    thrice = both + [cover("c2", 2), look("c3", at(11, 1), ["e2"], SEEN), often(1, at(11, 20), TURN), often(2, at(11, 20, 10), TURN), often(3, at(11, 20, 20), TURN), often(4, at(11, 20, 30), refused("BUSY"))]
    add("same-writer-asks-too-often", [16], thrice + [often(5, at(11, 22, 29), refused("BUSY")), often(5, at(11, 22, 30), TURN), often(6, at(11, 22, 31), refused("BUSY")), often(7, at(11, 22, 40), TURN)],
        "silent_seconds is 600, so a quarter has 150 seconds. The first statement leaves this time at 11:22:30 and the second at 11:22:40.")
    add("another-writer-may-still-ask", [16], thrice + [ask(turn(DAY[:2], at(11, 20, 40), 5, A, at(10, 1)), at(11, 20, 40), TURN)], "What b asked does not count for a.")
    add("asks-too-often-but-repeats", [16, 36], thrice + [often(3, at(11, 20, 20), TURN), often(1, at(11, 20), TURN)], "A turn that the member signed before is answered again and does not count.")
    add("asks-again-with-a-new-start", [16], thrice + [{**often(4, at(11, 20, 40), TURN, start=3), "proof": shown("c3", (A, B, D))}], "The longer start is new.")
    add("asks-again-with-a-new-last-covered", [16], begin + [look("c2", at(10, 1), ["e1"], SEEN), show("c2", (A, C, D), YES), often(1, at(11, 20), TURN, covered=at(9, 1)), often(2, at(11, 20, 10), TURN, covered=at(9, 1)), often(3, at(11, 20, 20), TURN, covered=at(9, 1)),
                                                       often(4, at(11, 20, 30), refused("BUSY"), covered=at(9, 1)), {**often(4, at(11, 20, 40), TURN), "proof": shown("c2", (A, B, D), "checkpoint")}], "The new writer shows that a newer checkpoint is covered.")
    add("a-valid-turn-ends-the-count", [16], thrice + [{**turned("t1", now(2)), "turn": turn(DAY[:2], at(11, 20, 20), 3, B, at(10, 1)), "cosigns": all_say((A, B, D), "turn", turn(DAY[:2], at(11, 20, 20), 3, B, at(10, 1)))},
                                                    ask({**turn(DAY[:2], at(11, 20, 50), 4, B, at(10, 1), "planned")}, at(11, 20, 50), TURN)], "The writer with the valid turn may ask for a planned one at once.")
    present = lambda step: {**step, "expect": {**step["expect"], "keys": "present"}}
    add("same-replies-after-new-keys", [16, 36], both + [cover("c2", 2), look("c3", at(11, 1), ["e2"], SEEN), ask(second, at(11, 20), TURN), {"do": "new-keys", "expect": {"keys": "new"}},
                                                         present(ask(second, at(11, 30), TURN)), present(look("c3", at(11, 30), [], SEEN)), present(show("c2", (A, C, D), YES))],
        "The member says once more what it said before, and signs it with its present keys. The digests stay the same.")
    planned, fault = {**t1, "reason": "planned", "issued_at": at(10, 10, 59)}, {**t1, "reason": "fault"}
    add("planned-turn", [16], both + [ask(planned, at(10, 10, 59), NOT_YOU), ask(planned, at(10, 10, 59), NOT_YOU, signed=[A]), ask(planned, at(10, 10, 59), TURN, signed=[A, B])], "The present writer a and the new one both sign.")
    own = {**planned, "writer": A}
    add("writer-names-itself", [15, 16], both + [ask(own, at(10, 10, 59), TURN)])
    add("planned-turn-of-a-silent-writer", [16], both + [ask(own, at(10, 11), NOT_YOU), ask(planned, at(10, 11), NOT_YOU, signed=[A, B]), ask({**t1, "issued_at": at(10, 11)}, at(10, 11), TURN)], "The writer is silent from 10:11 on.")
    keeps_back = {**own, "last_covered": at(10, 1), "issued_at": at(10, 20)}
    add("planned-turn-while-a-record-waits", [16], both + [cover("c2", 2), ask(keeps_back, at(10, 20), NOT_YOU, passed=at(10, 10)), ask(keeps_back, at(10, 20), TURN, passed=at(10, 10, 1))], "A record that waits for 600 seconds makes the reason silent true, and then no planned turn is.")
    add("planned-turn-after-a-contradiction", [16], both + [ask(own, at(10, 10, 59), NOT_YOU, fault=at(10, 10))])
    prolongs, follows = {**own, "last_covered": at(10, 1), "issued_at": at(11)}, turn(DAY[:2], at(11, 11), 2, covered=at(10, 1))
    add("planned-turn-restarts-no-time", [16], both + [cover("c2", 2), ask(prolongs, at(11), TURN), turned(prolongs, now(2)), ask({**follows, "issued_at": at(11, 10, 59)}, at(11, 10, 59), NOT_YOU), ask(follows, at(11, 11), TURN)],
        "The last covered checkpoint is from 10:01. The turn of 11:00 did not make the writer any faster.")
    add("turn-after-a-contradiction", [16], both + [ask(fault, at(10, 20), NOT_YOU), ask(fault, at(10, 20), TURN, fault=at(10, 19))])
    third = book_record(writers=[A, B, D])
    by_d = turn([], at(9, 12), writer=D, book=digest(third))
    cases.append(story("second-in-line-waits-longer", [16], [ask(by_d, at(9, 12, 29), NOT_YOU), ask(by_d, at(9, 12, 30), TURN)],
                       "The book began at 08:00, so its writer is silent from 09:10 on. Writer number 2 after it waits for one more quarter of 600 seconds.", member=C, book=third))
    first_b, hour = turn([], at(9, 10), writer=B, book=digest(third)), lambda second: at(10, 20 + second // 60, second % 60)
    of = lambda who, epoch, second: ask(turn([], hour(second), epoch, who, book=digest(third)), hour(second), TURN if (who, second) in ((D, 0), (A, 150), (B, 300)) else NOT_YOU)
    cases.append(story("writers-follow-in-a-circle", [15, 16], [turned(first_b, now(0)), of(A, 2, 0), of(D, 2, 0), of(A, 3, 149), of(A, 3, 150), of(B, 4, 299), of(B, 4, 300)],
                       "b writes since 09:10 and is silent from 10:20 on. After b comes d, then a, and b itself is the last.", member=C, book=third))
    to_a = turn([], at(9, 20), 2, A, reason="planned", book=digest(third))
    cases.append(story("planned-turn-back-changes-no-order", [16], [turned(first_b, now(0)), turned(to_a, now(0)), of(A, 3, 0), of(B, 3, 149), of(D, 3, 0), of(A, 4, 150)],
                       "b came last without a planned turn, so d is still the next. Otherwise a and b could pass the book to and fro for ever.", member=C, book=third))
    add("turn-to-somebody-else", [15, 16], both + [ask({**t1, "writer": D}, at(10, 20), NOT_YOU)])
    confirmed_c2 = behind(c1, confirmed=c2, entries=[E1], papers={digest(ORDER): ORDER})
    covered_c2 = behind(c2, confirmed=c2)
    add("start-leaves-out-what-is-confirmed", [16], both + [ask(turn(DAY[:1], at(10, 20), covered=at(9, 1)), at(10, 20), confirmed_c2)])
    with_other = turn([E0, other], at(10, 20), covered=at(9, 1))
    add("start-contradicts-what-is-confirmed", [16], both + [ask(with_other, at(10, 20), confirmed_c2, ["other"])])
    longer_other = turn([E0, other, E2], at(11, 20), covered=at(9, 1))
    add("longer-start-contradicts-what-is-confirmed", [16], both + [ask(longer_other, at(11, 20), confirmed_c2, ["other", "e2"], proof=all_say((A, B, D), "turn", longer_other))])
    longer = turn(DAY[:3], at(11, 20), covered=at(9, 1))
    add("start-with-entries-of-others", [16], both + [ask(longer, at(11, 20), MISSING, proof=shown("c3", (A,))), ask(longer, at(11, 20), MISSING, ["e2"]), ask(longer, at(11, 20), MISSING, ["e2"], proof=shown("c2")), ask(longer, at(11, 20), TURN, ["e2"], proof=shown("c3"))],
        "The entries are not enough. Statements of members have to show that exactly this history was checked.")
    asks = lambda expect, *proof: ask(longer, at(11, 20), expect, ["e2"], proof=[c for part in proof for c in part])
    add("start-shown-by-two-members", [2, 16], both + [asks(MISSING, shown("c3", (D,))), asks(MISSING, shown("c3", (D,)), shown("c3", (D,), "checkpoint")), asks(MISSING, shown("c3", (D, STRANGER))), asks(MISSING, shown({**c3, "term": "1"}, (B, D))),
                                                       asks(TURN, shown("c3", (B, D)))], "With 4 members and quorum 3 one can be dishonest, so one of two different members is honest.")
    earlier = turn(DAY[:3], at(11, 15), covered=at(9, 1))
    add("start-shown-by-another-members-turn", [11, 16], both + [asks(MISSING, all_say((A,), "turn", earlier)), asks(TURN, all_say((A,), "turn", earlier), shown("c3", (B,)))],
        "Member a had confirmed this history, lost its storage and has it again under its note. The statements that a quorum had seen it are gone, but the two that are left are enough.")
    dated = {**E2, "recorded_at": "2099-01-01T00:00:00Z"}
    from_future = turn(DAY[:2] + [dated], at(10, 20), covered=at(9, 1))
    add("start-with-an-entry-of-2099", [16], both + [ask(from_future, at(10, 20), MISSING, [dated], proof=shown(checkpoint_of(DAY[:2] + [dated], R2, at(10, 19)), (D,))), ask("t1", at(10, 20), TURN)],
        "One dishonest member and a new writer want to begin with an entry after which nothing could be entered until 2099.")
    begun_by_b, by_a = turn(DAY[:3], at(11, 20), covered=at(9, 1)), turn(DAY[:3], at(11, 40), 2, A, at(9, 1))
    add("start-of-an-earlier-turn", [16], both + [ask(by_a, at(11, 40), MISSING, ["e2"]), ask(by_a, at(11, 40), TURN, ["e2"], proof=shown(begun_by_b, statement="turn"))])
    add("start-shown-by-confirmations", [16], both + [asks(MISSING, shown("c3", (A,), "checkpoint")), asks(TURN, shown("c3", (A, B), "checkpoint"))])
    add("start-shown-by-another-kind", [9, 16], both + [asks(MISSING, all_say((A, B), "ready", c3))])
    add("start-that-is-covered", [16], both + [ask({**longer, "last_covered": at(11, 1)}, at(11, 20), MISSING, ["e2"]), cover("c3", 2), ask({**longer, "last_covered": at(11, 1)}, at(11, 20), NOT_YOU, ["e2"]),
                                               ask({**longer, "last_covered": at(11, 1), "issued_at": at(12, 12)}, at(12, 12), TURN, ["e2"])], "The covered checkpoint proves the start. The writer is silent again from 12:11 on.")
    unseen = turn([E0, E1, {**E2, "nonce": "other"}], at(11, 20), covered=at(10, 1))
    seen_by_others = shown(checkpoint_of([E0, E1, {**E2, "nonce": "other"}], R2, at(11, 1)))
    add("start-with-another-unconfirmed-entry", [16, 40], both + [cover("c2", 2), look("c3", at(11, 1), ["e2"], SEEN), ask(unseen, at(11, 20), MISSING, proof=seen_by_others), ask(unseen, at(11, 20), TURN, [{**E2, "nonce": "other"}], proof=seen_by_others)],
        "Member c has only seen entry 2 and not confirmed it, so it can still accept another one.")
    add("start-of-the-same-size-contradicts", [16], both + [ask(with_other, at(10, 20), confirmed_c2)])
    add("turn-of-another-book", [15, 16], both + [ask({**t1, "book": name("x")}, at(10, 20), WRONG)])
    add("turn-of-a-later-term", [15, 16], both + [ask({**t1, "term": "1"}, at(10, 20), MISSING)])
    new = next_term(DAY[:3])[0]
    cases.append(story("turn-of-an-earlier-term", [15, 16, 21], [ask(t1, at(10, 20), ENDED), turned(t1, ENDED)], member=C, book=new))
    add("turn-from-the-future", [16], both + [ask("t1", at(10, 14, 59), NOT_NOW), ask("t1", at(10, 15), TURN)], "Clocks may differ by 300 seconds. Whether the reason is true goes by the clock of the member.")
    seconds = lambda when: int((instant(when) - instant("1970-01-01T00:00:00Z")).total_seconds())
    numbered = {**t1, "epoch": str(seconds(at(10, 20)))}
    add("number-ahead-of-the-clock", [15, 16], both + [ask(numbered, at(10, 19, 59), NOT_NOW), ask(numbered, at(10, 20), TURN)], "Otherwise a writer could take a number ahead of all honest clocks, and an honest writer would come too late.")
    add("turn-with-an-old-instant", [16], both + [ask("t1", at(10, 25, 1), NOT_NOW), ask("t1", at(10, 25), TURN)])
    add("older-covered-one-arrives-later", [16], both + [cover("c2", 2), cover("c1", 2), ask(turn(DAY[:2], at(11, 20), covered=at(9, 1)), at(11, 20), covered_c2), ask(turn(DAY[:2], at(11, 20), covered=at(10, 1)), at(11, 20), TURN)])
    early = turn(DAY[:2], at(10, 5), covered=at(9, 1))
    voted_out = both + [ask(early, at(10, 5), NOT_YOU), ask(early, at(10, 5), TURN, ended=at(10, 4))]
    cases.append(story("voted-out-writer-accepts-another", [16], voted_out, "Member a is the writer, and at 10:04 another member refused it with EPOCH_ENDED. Without its statement three members of four could be missing one.", member=A, book="book"))
    own_turn = lambda epoch, when, reason: turn(DAY[:2], when, epoch, A, at(9, 1), reason)
    cases.append(story("voted-out-writer-asks-for-itself", [16], both + [ask(own_turn(1, at(10, 5), "planned"), at(10, 5), TURN, ended=at(10, 4)), ask(own_turn(2, at(10, 6, 29), "silent"), at(10, 6, 29), NOT_YOU, ended=at(10, 4)),
                       ask(own_turn(2, at(10, 6, 30), "silent"), at(10, 6, 30), TURN, ended=at(10, 4))], "Other members refuse a planned turn while a record waits. Then it asks with the reason silent, as the last one in the circle, a quarter of silent_seconds after 10:04.", member=A, book="book"))
    cases.append(story("voted-out-writer-after-the-turn-of-another", [16], both + [ask(early, at(10, 5), TURN, ended=at(10, 4)), turned({**early}, now(2)), ask(turn(DAY[:2], at(10, 6), 2, B, at(9, 1), "planned"), at(10, 6), TURN, signed=[B], ended=at(10, 4))],
                       "The turn of writer b is valid. Then the reason of member a is over, and it accepts the planned turn that b asks for.", member=A, book="book"))
    only_start = {**head(DAY[:2], R1, at(10, 21)), "epoch": "1", "writer": B}
    add("first-checkpoint-without-its-turn", [10, 17, 19], both + [ask("t1", at(10, 20), TURN), turned("t1", now(2)), look(only_start, at(10, 21), [], WRONG)],
        "The new writer brings only the history of start. So nothing would state the time without a writer.")
    add("one-liar-brings-no-turn-about", [15, 16], both + [ask(early, at(10, 5), NOT_YOU), turned(early, NOT_YOU, who=(A, D))],
        "Member d told writer a a wrong EPOCH_ENDED. Then a and d agree to writer b, and every other honest member judges the reason itself. Two of four make no writer.")
    hourly = [head(DAY[:2], R1, at(10 + n, 1)) for n in range(4)]
    covers = lambda c: {"do": "cover", "checkpoint": c, "cosigns": all_say((A, C, D), "checkpoint", c), "expect": now(2)}
    add("quiet-book-over-three-pulses", [16, 44], both + [covers(hourly[0]), ask(turn(DAY[:2], at(10, 59), covered=at(10, 1)), at(10, 59), NOT_YOU)] + [step for n, c in enumerate(hourly[1:], 11) for step in (
        look(c, at(n, 1), [], SEEN), show(c, (A, C, D), YES), covers(c), ask(turn(DAY[:2], at(n, 59), covered=at(n, 1)), at(n, 59), NOT_YOU))],
        "Nothing is entered. The writer sends the statements that covered each checkpoint at once, so member c never finds it silent.")
    add("covering-statements-come-with-the-repetition", [16, 44], both + [ask(turn(DAY[:2], at(10, 10), covered=at(9, 1)), at(10, 10), NOT_YOU), covers(hourly[0]), ask(turn(DAY[:2], at(10, 20), covered=at(10, 1)), at(10, 20), NOT_YOU)],
        "The first message with these statements was lost. Without the second one the writer would be silent for c from 10:11 on.")
    add("refusal-of-somebody-else-is-no-reason", [16], both + [ask(early, at(10, 5), NOT_YOU, ended=at(10, 4))], "Member c is not the writer.")
    add("newest-covered-checkpoint", [15, 16], both + [cover("c2", 2), ask("t1", at(10, 20), covered_c2)], "The new writer has to know the covered checkpoint of 10:01.")
    ahead = turn(DAY[:2], at(11, 12), covered=at(10, 1))
    add("newer-covered-checkpoint-not-shown", [16], both + [ask(ahead, at(11, 12), MISSING), cover("c2", 2), ask(ahead, at(11, 12), TURN)])
    add("same-epoch-twice", [16], both + [ask("t1", at(10, 20), TURN), ask({**t1, "issued_at": at(10, 21)}, at(10, 21), ENDED)])
    add("valid-turn-replaces-what-was-confirmed", [16], both + [turned(with_other, now(2), ["other"]), ask(turn(DAY[:2], at(10, 40), 2, A, at(9, 1), "planned"), at(10, 40), behind(c1, accepted_turn=with_other, entries=[other], papers={digest(ORDER): ORDER}), ["e1"], signed=[A, B])],
        "Member c had confirmed e1, but no quorum had. The valid turn starts with another entry, and from then on it counts.")
    add("turn-without-a-quorum", [15], both + [turned("t1", NOT_YOU, who=(B, D))])
    add("two-valid-turns-for-one-epoch", [16, 24], both + [turned("t1", now(2)), turned({**t1, "issued_at": at(10, 21)}, CONFLICT)])
    after_turn = both + [turned("t1", now(2))]

    def first_entry(what, rules, item, rows, expect):
        add(what, rules, after_turn + [look(head(DAY[:2] + [item], rows, at(10, 21), 1, B), at(10, 21), [item], expect)])
    begun = entry(2, "turn", at(10, 21), records=[digest(t1)], since=at(9, 1), names=[called("pause")])
    paused = R1 + [name_row("pause", 2)]
    first_entry("first-entry-of-an-epoch", [17, 19, 22], begun, paused, SEEN)
    first_entry("new-writer-forgets-a-balance", [17, 22], begun, [r for r in paused if r.get("part") != "held"], WRONG)
    first_entry("epoch-begins-with-a-payment", [17], {**E2, "recorded_at": at(10, 1)}, R2, WRONG)
    first_entry("epoch-begins-with-another-turn", [17], {**begun, "records": [name("another turn")]}, paused, WRONG)
    begins, once_more = look(head(DAY[:2] + [begun], paused, at(10, 21), 1, B), at(10, 21), [begun], SEEN), entry(3, "turn", at(10, 21, 30), records=[digest(t1)])
    add("epoch-begins-twice", [17], after_turn + [begins, look(head(DAY[:2] + [begun, once_more], paused, at(10, 21, 30), 1, B), at(10, 21, 30), [once_more], WRONG)])
    soon = {**E2, "position": "3", "recorded_at": at(10, 21, 30)}
    soon_rows = [name_row(SCOPE, 3, QUOTE_ENDS) if r.get("name") == SCOPE else r for r in R2] + [name_row("pause", 2)]
    add("payment-after-the-pause", [17, 19], after_turn + [begins, look(head(DAY[:2] + [begun, soon], soon_rows, at(10, 21, 30), 1, B), at(10, 21, 30), [soon], SEEN)], "The time since the end of the pause counts.")
    first_entry("epoch-begins-with-another-kind", [17], {**begun, "kind": "post"}, paused, WRONG)
    add("older-turn-arrives-later", [15, 16], both + [turned({**t1, "epoch": "2"}, now(2)), turned("t1", ENDED)])
    first_entry("turn-hides-the-pause", [19], {**begun, "since": None, "names": []}, R1, WRONG)
    nothing = lambda position, when, since=None, last=None: entry(position, "post", when, since=since, names=[called("pause", last)] if since else [])
    with_pause = lambda position: R0 + [name_row("pause", position)]
    alone = lambda line, rows, when, *more: look(head([E0, *line], rows, when, *more), when, line, SEEN)
    add("empty-checkpoint-in-time", [8, 19], begin + [alone([], R0, at(10, 6))], "3,900 seconds after the covered one: made again after 240 seconds and still in time.")
    add("empty-checkpoint-hides-a-pause", [8, 19], begin + [look(head(DAY[:1], R0, at(10, 6, 1)), at(10, 6, 1), [], NOT_NOW), alone([nothing(1, at(10, 6, 1), at(9, 1))], with_pause(1), at(10, 6, 1))],
        "The writer adds an entry of kind post that only states the pause.")
    old_one = nothing(1, at(9, 1, 1))
    add("entry-dated-back-hides-a-pause", [10, 19], begin + [look(head([E0, old_one], R0, at(14)), at(14), [old_one], NOT_NOW), alone([old_one, nothing(2, at(14), at(9, 1))], with_pause(2), at(14))],
        "The entry itself is one second behind the covered checkpoint, but the checkpoint is not.")
    add("made-again-after-a-pause", [19, 44], begin + [alone([nothing(1, at(10, 5), at(9, 1))], with_pause(1), at(10, 5)), look(head([E0, nothing(1, at(10, 5), at(9, 1))], with_pause(1), at(10, 9)), at(10, 9), [], SEEN)], "Nobody covered the first one. The time counts from the end of the pause that it states.")
    for what, gone, expect, note in (("pause-in-a-planned-turn-counts", at(10, 2), TURN, "61 minutes in the entry of its own planned turn, and 5 hours and 28 minutes behind it."),
                                     ("quiet-time-before-a-planned-turn-does-not-count", at(9, 59), NOT_YOU, "The 58 minutes before the planned turn are not longer than pulse_seconds, so nobody was late.")):
        away = {**own, "start": {"size": "1", "root": root(DAY_NAMES[:1])}, "issued_at": gone}
        long_away, in_the_afternoon = entry(1, "turn", gone, records=[digest(away)], since=at(9, 1), names=[called("pause")]), at(15, 30)
        hidden = nothing(2, in_the_afternoon, gone, "1")
        of_a = head([E0, long_away, hidden], with_pause(2), in_the_afternoon, 1, A)
        add(what, [16, 19], begin + [ask(away, gone, TURN), turned(away, now(1)), look(of_a, in_the_afternoon, [long_away, hidden], SEEN), {**cover("c1", 1), "checkpoint": of_a, "cosigns": all_say((A, B, D), "checkpoint", of_a)},
                                     ask(turn([E0, long_away, hidden], in_the_afternoon, 2, B, in_the_afternoon), in_the_afternoon, expect)], note)
    night, soon = at(16, 10), at(16, 30)
    first_try, second_try = turn(DAY[:1], night, 1, B, at(9, 1)), {**turn(DAY[:1], at(16, 11), 2, B, at(9, 1), "planned")}
    states_all = entry(1, "turn", at(16, 11), records=[digest(second_try)], since=at(9, 1), names=[called("pause")])
    of_b = head([E0, states_all], with_pause(1), at(16, 11), 2, B)
    add("pause-of-the-writer-before-does-not-count", [16, 19], begin + [ask(first_try, night, TURN), turned(first_try, now(1)), ask({**second_try}, at(16, 11), TURN), turned(second_try, now(1)), look(of_b, at(16, 11), [states_all], SEEN),
                                                                        {**cover("c1", 1), "checkpoint": of_b, "cosigns": all_say((A, B, D), "checkpoint", of_b)}, ask(turn([E0, states_all], soon, 3, A, at(16, 11)), soon, NOT_YOU)],
        "The entry of the first turn of B was never covered. The one of its planned turn states 7 hours, in which A was the writer.")
    e1_late = {**E1, "recorded_at": at(10, 2)}
    c2_late = head([E0, e1_late], R1, at(10, 2))
    e2_late = {**E2, "recorded_at": at(11, 3)}
    c3_late2 = head([E0, e1_late, e2_late], R2, at(11, 3))
    add("first-covered-checkpoint-known-late", [10, 19], begin + [look(c2_late, at(10, 2), [e1_late], SEEN), show(c2_late, (A, B, C), YES),
                                                                   {"do": "cover", "checkpoint": c2_late, "cosigns": all_say((A, B, C), "checkpoint", c2_late), "expect": now(2)},
                                                                   look(c3_late2, at(11, 3), [e2_late], WRONG)],
        "The first covered checkpoint of 09:01 became known late, so since null at 10:02 is accepted. After a second covered checkpoint, since null at 11:03 is not.")
    stmt_c2, stmt_c3, stmt_seen = say(C, "checkpoint", c2), say(C, "checkpoint", c3), say(C, "seen", c2)
    resign = lambda stmt, expect: {"do": "resign", "statement": stmt, "expect": expect}
    add("resign-compares-the-instant", [21], begin + [look("c2", at(10, 1), ["e1"], SEEN), {**show("c2", (A, C, D), YES), "at": at(10, 1, 5)}, resign(stmt_c2, WRONG),
                                                       resign({**stmt_c2, "issued_at": at(10, 1, 5)}, {"digest": digest({**stmt_c2, "issued_at": at(10, 1, 5)}), "keys": "identity"})],
        "Member c made its statement five seconds after the checkpoint. One with another issued_at has another digest, and c never made it.")
    add("resign-statement-in-later-epoch", [21], both + [turned("t1", now(2)), resign(stmt_c2, {"digest": digest(stmt_c2), "keys": "identity"}), resign(stmt_c3, WRONG), resign(stmt_seen, WRONG)],
        "Member c signs its own checkpoint statement from epoch 0 again with identity keys alone, and refuses statements it never made.")
    new_end_rec, end_entry = next_term(DAY[:3])
    end_head = head(DAY[:3] + [end_entry], R2_AT_NOON, at(12, 1))
    stmt_end = say(C, "checkpoint", end_head)
    stmt_never = say(C, "checkpoint", head(DAY[:3] + [end_entry], R2_AT_NOON, at(12, 2)))
    cases.append(story("resign-statement-in-later-term", [21], [resign(stmt_end, {"digest": digest(stmt_end), "keys": "identity"}), resign(stmt_never, WRONG)],
                       "In term 1, member c still signs its checkpoint statement from term 0 again with identity keys alone.",
                       member=C, book=new_end_rec, holds=DAY[:3] + [end_entry], covered=at(12, 1), made=[stmt_end]))
    book_p = book_record(nonce="book-p")
    p_name = digest(book_p)
    book_q = book_record(rules={**RULES, "limits": most(1000, p_name)}, nonce="book-q")
    q_name = digest(book_q)
    wp_q = paid_in("outside:bank/opening", BUYER, 5000, p_name)
    p0_q = entry(0, "post", at(8), p_name, records=[digest(wp_q)], names=[called("outside:bank/opening")], postings=postings((BUYER, "free", 5000), ("own", "free", -5000)))
    lim_q = entry(0, "limit", at(9), q_name, limits=[{"book": p_name, **EUR, "amount": "1000"}])
    tr_q = transfer(book=p_name, to_book=q_name)
    p1_q = out(1, at(10), tr_q, 0, lim_q, book=p_name)
    p_rows = [balance(BUYER, "free", 4300), balance("own", "free", -5000), balance("book:" + q_name, "held", 700), name_row("outside:bank/opening", 0),
              name_row(N(["wwap.transfer", BUYER, "t1"]), 1, at(12)), counters(q_name, 1), transit(q_name, 0, BUYER, 700)]
    p_head = head([p0_q, p1_q], p_rows, at(10, 1), book=p_name)
    p_cosigns = all_say((A, C, D), "checkpoint", p_head)
    cert_p = {"type": "wwap.certificate", "version": 1, "book": p_name, "terms": [{"record": book_p, "consents": consents(book_p), "proof": None}],
              "head": {"turn": None, "checkpoint": p_head, "cosigns": p_cosigns}, "entries": [{"entry": p1_q, "tiles": path([digest(p0_q), digest(p1_q)], 1)}]}
    in_q = taken_in(1, at(10, 5), tr_q, p1_q, book=q_name)
    wq_dep = paid_in("outside:bank/q", FRIEND, 100, q_name)
    dep_q = entry(2, "post", at(10, 10), q_name, records=[digest(wq_dep)], names=[called("outside:bank/q")], postings=postings((FRIEND, "free", 100), ("own", "free", -100)))
    rq1 = [limit_row(p_name, 1000), balance(MAKER, "free", 700), balance("book:" + p_name, "free", -700), counters(p_name, taken=1)]
    rq2 = rq1 + [balance(FRIEND, "free", 100), balance("own", "free", -100), name_row("outside:bank/q", 2)]
    cq2, cq3 = head([lim_q, in_q], rq1, at(10, 6), book=q_name), head([lim_q, in_q, dep_q], rq2, at(10, 11), book=q_name)
    ended_p = [digest(c) for c in p_cosigns]
    cases.append(story("covered-entry-with-ended-cross-book-keys", [10, 14, 29], [
        {"do": "checkpoint", "checkpoint": cq2, "at": at(10, 6), "entries": [lim_q, in_q], "papers": [tr_q], "certificates": {digest(p1_q): cert_p}, "expect": NOT_YOU},
        {"do": "cover", "checkpoint": cq2, "cosigns": all_say((A, B, D), "checkpoint", cq2), "expect": now(0)},
        {"do": "checkpoint", "checkpoint": cq3, "at": at(10, 11), "entries": [lim_q, in_q, dep_q], "papers": [tr_q, wq_dep], "certificates": {digest(p1_q): cert_p}, "expect": SEEN}],
        "An uncovered entry with ended cross-book keys is refused. Once covered, a member checking from zero accepts it.",
        member=C, book=book_q, not_accepted=ended_p))
    q_short = {**turn([lim_q], at(11, 20), 1, B, None), "book": q_name}
    cases.append(story("refused-turn-sends-the-certificate-of-the-other-book", [16, 29], [
        {"do": "checkpoint", "checkpoint": cq2, "at": at(10, 6), "entries": [lim_q, in_q], "papers": [tr_q], "certificates": {digest(p1_q): cert_p}, "expect": SEEN},
        {"do": "show", "checkpoint": cq2, "cosigns": all_say((A, C, D), "seen", cq2), "expect": YES},
        ask(q_short, at(11, 20), {**NOT_NOW, "sends": {"covered": None, "turn": None, "confirmed": {"checkpoint": cq2, "cosigns": all_say((A, C, D), "seen", cq2)}, "entries": [lim_q, in_q],
                                                       "papers": {digest(tr_q): tr_q, "certificates": {digest(p1_q): cert_p}}}})],
        "The new writer cannot check the entry of kind in without the certificate of the first book.", member=C, book=book_q))
    other_cert = {**cert_p, "entries": [{"entry": p0_q, "tiles": path([digest(p0_q), digest(p1_q)], 0)}]}
    cases.append(story("refused-turn-sends-a-certificate-that-came-before-another-one", [16, 29], [
        {"do": "checkpoint", "checkpoint": cq2, "at": at(10, 6), "entries": [lim_q, in_q], "papers": [tr_q], "certificates": {digest(p1_q): cert_p}, "expect": SEEN},
        {"do": "show", "checkpoint": cq2, "cosigns": all_say((A, C, D), "seen", cq2), "expect": YES},
        {"do": "checkpoint", "checkpoint": cq3, "at": at(10, 11), "entries": [dep_q], "papers": [wq_dep], "certificates": {digest(p0_q): other_cert}, "expect": SEEN},
        {"do": "show", "checkpoint": cq3, "cosigns": all_say((A, C, D), "seen", cq3), "expect": YES},
        ask(q_short, at(11, 20), {**NOT_NOW, "sends": {"covered": None, "turn": None, "confirmed": {"checkpoint": cq3, "cosigns": all_say((A, C, D), "seen", cq3)}, "entries": [lim_q, in_q, dep_q],
                                                       "papers": {digest(tr_q): tr_q, digest(wq_dep): wq_dep, "certificates": {digest(p1_q): cert_p}}}})],
        "Another certificate came with the next checkpoint. The first one is still needed for the entry of kind in.", member=C, book=book_q))
    # LDG-016 and LDG-029: book q refuses the payment, and book p gives the money back. The entry of kind out is covered before, so it comes with the papers
    ref_q = refusal(1, at(10, 5), tr_q, p1_q, book=q_name)
    q_rows = [limit_row(p_name, 1000), counters(p_name, taken=1, refused_now=1)]
    q_first, q_refused = head([lim_q], q_rows[:1], at(9, 1), book=q_name), head([lim_q, ref_q], q_rows, at(10, 6), book=q_name)
    for what, above, note in (("comparison", [{**EUR, "amount": "100"}], "Other members compared the first book for this large credit and found too few holders."), ("contradiction", [], "Other members hold two histories of the first book.")):
        # LDG-010, point 4: this member lacks the reason of the others. It gives nothing for the entry, and follows it once it is covered
        careful = book_record(rules={**RULES, "limits": most(1000, p_name), "compare_above": above}, nonce="book-q-" + what[:4])
        there = digest(careful)
        paying = transfer(book=p_name, to_book=there)
        left = out(1, at(10), paying, 0, {**lim_q, "book": there}, book=p_name)
        line = [{**lim_q, "book": there}, refusal(1, at(10, 5), paying, left, book=there)]
        money = paid_in("outside:bank/q", FRIEND, 100, there)
        line.append(entry(2, "post", at(10, 10), there, records=[digest(money)], names=[called("outside:bank/q")], postings=postings((FRIEND, "free", 100), ("own", "free", -100))))
        rows = [limit_row(p_name, 1000), counters(p_name, taken=1, refused_now=1)]
        first_two, all_three = head(line[:2], rows, at(10, 6), book=there), head(line, rows + [balance(FRIEND, "free", 100), balance("own", "free", -100), name_row("outside:bank/q", 2)], at(10, 11), book=there)
        paying_book = head([p0_q, left], p_rows, at(10, 1), book=p_name)
        proves = {**cert_p, "head": {"turn": None, "checkpoint": paying_book, "cosigns": all_say((A, C, D), "checkpoint", paying_book)}, "entries": [{"entry": left, "tiles": path([digest(p0_q), digest(left)], 1)}]}
        cases.append(story("covered-refusal-because-of-a-%s-that-this-member-lacks" % what, [10, 24 if above == [] else 46], [
            {"do": "checkpoint", "checkpoint": first_two, "at": at(10, 6), "entries": line[:2], "papers": [paying], "certificates": {digest(left): proves}, "expect": NOT_YOU},
            {"do": "cover", "checkpoint": first_two, "cosigns": all_say((A, B, D), "checkpoint", first_two), "expect": now(0)},
            {"do": "checkpoint", "checkpoint": all_three, "at": at(10, 11), "entries": line, "papers": [paying, money], "certificates": {digest(left): proves}, "expect": SEEN}],
            note + " This member has no reason of its own, so it gives nothing before the refusal is covered. Then the order is final and it goes on.", member=C, book=careful))
    of_q = lambda c, entries, number: {"type": "wwap.certificate", "version": 1, "book": q_name, "terms": [{"record": book_q, "consents": consents(book_q), "proof": None}],
                                       "head": {"turn": None, "checkpoint": c, "cosigns": all_say((A, C, D), "checkpoint", c)}, "entries": [{"entry": entries[number], "tiles": path([digest(e) for e in entries], number)}]}
    limit_shown, refusal_shown = of_q(q_first, [lim_q], 0), of_q(q_refused, [lim_q, ref_q], 1)
    p2_back = back(2, at(10, 10), tr_q, p1_q, ref_q)
    p_after = [balance(BUYER, "free", 5000), balance("own", "free", -5000), name_row("outside:bank/opening", 0), name_row(N(["wwap.transfer", BUYER, "t1"]), 1, at(12)), counters(q_name, 1, 1)]
    cp3 = head([p0_q, p1_q, p2_back], p_after, at(10, 11), book=p_name)
    p_short = turn([p0_q, p1_q], at(11, 20), 1, B, at(10, 1), book=p_name)
    cases.append(story("refused-turn-sends-the-payment-that-came-back", [16, 29], [
        {"do": "checkpoint", "checkpoint": p_head, "at": at(10, 1), "entries": [p0_q, p1_q], "papers": [wp_q, tr_q, lim_q], "certificates": {digest(lim_q): limit_shown}, "expect": SEEN},
        {"do": "show", "checkpoint": p_head, "cosigns": all_say((A, C, D), "seen", p_head), "expect": YES},
        {"do": "cover", "checkpoint": p_head, "cosigns": p_cosigns, "expect": now(2)},
        {"do": "checkpoint", "checkpoint": cp3, "at": at(10, 11), "entries": [p2_back], "papers": [ref_q, p1_q], "certificates": {digest(ref_q): refusal_shown}, "expect": SEEN},
        {"do": "show", "checkpoint": cp3, "cosigns": all_say((A, C, D), "seen", cp3), "expect": YES},
        ask(p_short, at(11, 20), {**NOT_NOW, "sends": {"covered": {"checkpoint": p_head, "cosigns": p_cosigns}, "turn": None, "confirmed": {"checkpoint": cp3, "cosigns": all_say((A, C, D), "seen", cp3)}, "entries": [p2_back],
                                                       "papers": {digest(ref_q): ref_q, digest(p1_q): p1_q, "certificates": {digest(ref_q): refusal_shown}}}})],
        "The entry of kind back names the refusal of the other book, and this refusal names the entry with which the money had left. The new writer needs both, and the certificate of the refusal.", member=C, book=book_p))
    bad_cert_p = copy.deepcopy(cert_p)
    bad_cert_p["entries"][0]["entry"]["nonce"] = "tampered"
    cases.append(story("covered-entry-with-tampered-cross-book-certificate", [10, 14, 29], [
        {"do": "cover", "checkpoint": cq2, "cosigns": all_say((A, B, D), "checkpoint", cq2), "expect": now(0)},
        {"do": "checkpoint", "checkpoint": cq3, "at": at(10, 11), "entries": [lim_q, in_q, dep_q], "papers": [tr_q, wq_dep], "certificates": {digest(p1_q): bad_cert_p}, "expect": WRONG}],
        "Tampering with the cross-book certificate still fails even when the entry is covered.",
        member=C, book=book_q, not_accepted=ended_p))
    cases += _members_dead_writer(records, begin, both, other, other_rows, look, show, cover, turned, ask, shown, now)
    write("members", "What one member of a book signs, step by step. checkpoint: a checkpoint arrives, with the entries that the member does not have. show: the writer shows statements about it. cover: a checkpoint arrives with the statements that cover it. "
          "ask-turn: a possible writer asks. passed is null or the instant at which the member passed a record to the writer that no covered checkpoint contains, and contradiction is null or the instant at which it learned that the writer contradicts itself. "
          "signed_by has the identities that signed the turn. proof has the statements that the new writer shows for the start. turned: a turn arrives with statements. "
          "confirmed is the size that the member has then confirmed. forked has the identities of which only this member holds a fork. The member holds the signed records in records, and when a step has papers, only those named there and in earlier steps. All signatures are good.", cases, records)


def _members_dead_writer(records, begin, both, other, other_rows, look, show, cover, turned, ask, shown, now):
    """LDG-016, LDG-009, LDG-014 and LDG-036 cases for a dead writer: refusing replies, ended keys, newer last_covered, and next_start."""
    c1, c2, c2x, c3, t1 = (records[k] for k in ("c1", "c2", "c2x", "c3", "t1"))
    hist = lambda es: {"size": str(len(es)), "root": root([digest(e) for e in es])}
    head_c1 = {"checkpoint": c1, "cosigns": all_say((A, B, D), "checkpoint", c1)}
    head_c2 = {"checkpoint": c2, "cosigns": all_say((A, B, D), "checkpoint", c2)}
    proof_c2 = {"checkpoint": c2, "cosigns": all_say((A, C, D), "seen", c2)}
    out = []

    def add(what, rules, steps, note=None, **more):
        out.append(story(what, rules, steps, note, member=C, book="book", **more))

    # first review, case 1a: refusing member sends covered head, entry, its record, and seen statements
    behind_c2 = {**NOT_NOW, "sends": {"covered": head_c1, "turn": None, "confirmed": proof_c2, "entries": [E1], "papers": {digest(ORDER): ORDER}}}
    add("refused-turn-sends-confirmed-checkpoint", [16], both + [ask(turn(DAY[:1], at(10, 20), covered=at(9, 1)), at(10, 20), behind_c2)])

    # first review, case 2: member confirmed by valid turn whose start is not covered sends turn, turn cosigns, and entries from covered checkpoint on
    t2_short = turn(DAY[:1], at(11, 35), 2, A, at(9, 1))
    behind_turn = {**NOT_NOW, "sends": {"covered": head_c1, "turn": {"record": t1, "cosigns": all_say((A, B, D), "turn", t1)}, "confirmed": None, "entries": [E1], "papers": {digest(ORDER): ORDER}}}
    add("refused-turn-sends-valid-turn-and-entries", [16], begin + [turned("t1", now(2), ["e1"]), ask(t2_short, at(11, 35), behind_turn)],
        "Member c took over t1 whose start is not covered, and sends t1 with the entries after c1.")

    # second review, case 3 (member side): only last_covered is stale
    behind_covered = {**NOT_NOW, "sends": {"covered": head_c2, "turn": None, "confirmed": proof_c2, "entries": [], "papers": {}}}
    add("only-last-covered-is-stale-sends-covered", [16], both + [cover("c2", 2), ask("t1", at(10, 20), behind_covered), ask(turn(DAY[:2], at(11, 12), 2, B, at(10, 1)), at(11, 12), TURN)],
        "start matches what c confirmed, only last_covered is older than c2.")

    # first review, case 4: start = c2 with seen of A, B, D while writer A is revoked (only 2 count = 2q - n)
    revoked_seen = [digest(say(A, "seen", c2))]
    add("start-with-revoked-writers-seen", [9, 16], begin + [
        ask("t1", at(10, 20), MISSING, ["e1"], proof=all_say((A, B), "seen", c2)),
        ask("t1", at(10, 20), MISSING, ["e1"], proof=all_say((B,), "seen", c2)),
        ask("t1", at(10, 20), TURN, ["e1"], proof=all_say((A, B, D), "seen", c2))],
        "Writer a is revoked so its statement seen does not count; b and d alone give 2q - n = 2.", not_accepted=revoked_seen)

    # first review, case 5: newer last_covered with checkpoint of 2q - n members (writer A revoked), and start must extend it
    revoked_cp = [digest(say(A, "checkpoint", c2)), digest(c2)]
    t_short = turn(DAY[:1], at(11, 12), 1, B, at(10, 1))
    t_fork = turn([E0, other], at(11, 12), 1, B, at(10, 1))
    t_c2 = turn(DAY[:2], at(11, 12), 1, B, at(10, 1))
    t_c3 = turn(DAY[:3], at(11, 12), 1, B, at(10, 1))
    add("newer-last-covered-with-two-confirmations", [9, 16], begin + [
        ask(t_short, at(11, 12), MISSING, proof=all_say((B, D), "checkpoint", c2)),
        ask(t_fork, at(11, 12), MISSING, ["other"], proof=all_say((B, D), "checkpoint", c2) + all_say((B, D), "seen", c2x)),
        ask(t_c2, at(11, 12), MISSING, ["e1"], proof=all_say((A, B), "checkpoint", c2)),
        ask(t_c2, at(11, 12), MISSING, ["e1"], proof=all_say((B, D), "seen", c2)),
        ask(t_c2, at(11, 12), TURN, ["e1"], proof=all_say((A, B, D), "checkpoint", c2))],
        "c2 is newer than c1 and its writer a is revoked. checkpoint from b and d (2q - n) proves last_covered once start extends c2.", not_accepted=revoked_cp)
    add("newer-last-covered-extended-by-longer-start", [9, 16], begin + [
        ask(t_c3, at(11, 12), MISSING, ["e1", "e2"], proof=all_say((B, D), "checkpoint", c2)),
        ask(t_c3, at(11, 12), TURN, ["e1", "e2"], proof=all_say((B, D), "checkpoint", c2) + all_say((B, D), "seen", c3))],
        "start extends c2 with entry 2, so it needs checkpoint for c2 and 2q - n statements for c3.", not_accepted=revoked_cp)

    # first review, case 6: valid turn whose writer is revoked; 3 statements that count -> followed; 2 that count -> refused
    with_x = book_record(writers=[A, NEW, B], nonce="book-with-x")
    bx = digest(with_x)
    bank_x = paid_in(BANK, BUYER, 5000, book=bx)
    e0x = {**E0, "book": bx, "records": [digest(bank_x)]}
    e1x, otherx = {**E1, "book": bx}, {**other, "book": bx}
    c1x, c2x_ok = head([e0x], R0, at(9, 1), book=bx), head([e0x, e1x], R1, at(10, 1), book=bx)
    tx = turn([e0x, otherx], at(10, 20), 1, NEW, at(9, 1), book=bx)
    tb_e1, tb_other = turn([e0x, e1x], at(11, 35), 2, B, at(9, 1), book=bx), turn([e0x, otherx], at(11, 35), 2, B, at(9, 1), book=bx)
    prep_x = [{**look(c1x, at(9, 1), [e0x], SEEN), "papers": [bank_x]}, show(c1x, (A, B, C), YES), {**cover("c1", 1), "checkpoint": c1x, "cosigns": all_say((A, B, D), "checkpoint", c1x)},
              {**look(c2x_ok, at(10, 1), [e1x], SEEN), "papers": [ORDER]}, show(c2x_ok, (A, C, D), YES)]
    out.append(story("valid-turn-of-revoked-writer-followed", [9, 16], prep_x + [
        turned(tx, now(2), [otherx], who=(A, B, D)), ask(tb_e1, at(11, 35), behind(c1x, accepted_turn=tx, entries=[otherx], papers={digest(ORDER): ORDER}), [e1x]), ask(tb_other, at(11, 35), TURN)],
        "Writer new is revoked, but three turn statements still count, so member c follows tx.", member=C, book=with_x, not_accepted=[digest(tx)]))
    out.append(story("turn-of-revoked-writer-with-two-statements", [9, 16], prep_x + [
        turned(tx, NOT_YOU, [otherx], who=(A, B, D)), ask(tb_other, at(11, 35), behind(c1x, confirmed=c2x_ok, entries=[e1x], papers={digest(ORDER): ORDER}), [otherx], proof=all_say((A, B), "turn", tx))],
        "Only two turn statements count (d's is not accepted), so c does not follow tx and refuses its start.", member=C, book=with_x, not_accepted=[digest(tx), digest(say(D, "turn", tx))]))

    # second review, case 10 (member side): oversized start evidence arrives in two copies
    add("turn-start-evidence-in-two-copies", [16, 36], [{**begin[0], "papers": ["from-bank"]}, *begin[1:],
        {**ask("t1", at(10, 20), MISSING, ["e1"], proof=shown("c2")), "papers": []},
        {**ask("t1", at(10, 20), TURN, [], proof=shown("c2")), "papers": ["order"]}],
        "The first copy of the turn lacks the order named by entry 1; the second copy supplies it.")

    # Choice of the new writer (next_start / proven_start): first review, case 3, #7, #8 and second review, case 3, #8, #10
    p1 = {digest(ORDER): ORDER}
    p12 = {digest(ORDER): ORDER, digest(EVENT): EVENT}
    r_c2_seen = {"covered": head_c1, "turn": None, "confirmed": {"checkpoint": c2, "cosigns": all_say((A, B, C), "seen", c2)}, "entries": [E1], "papers": p1}
    r_c3_partial = {"covered": head_c1, "turn": None, "confirmed": {"checkpoint": c3, "cosigns": all_say((A, B), "seen", c3)}, "entries": [E1, E2], "papers": p12}
    r_c3_quorum = {"covered": head_c1, "turn": None, "confirmed": {"checkpoint": c3, "cosigns": all_say((A, B, C), "seen", c3)}, "entries": [E1, E2], "papers": p12}
    r_t1 = {"covered": head_c1, "turn": {"record": t1, "cosigns": all_say((A, B, D), "turn", t1)}, "confirmed": None, "entries": [E1], "papers": p1}
    r_c1_only = {"covered": head_c1, "turn": None, "confirmed": None, "entries": [], "papers": {}}
    r_c2_covered = {"covered": head_c2, "turn": None, "confirmed": None, "entries": [], "papers": {}}
    t_c3 = turn(DAY[:3], at(11, 20), 1, B, at(9, 1))
    r_mixed = {"covered": head_c1, "turn": {"record": t_c3, "cosigns": all_say((D,), "turn", t_c3)}, "confirmed": {"checkpoint": c3, "cosigns": all_say((A, B), "seen", c3) + all_say((D,), "turn", t_c3)}, "entries": [E1, E2], "papers": p12}
    r_no_entry = {**r_c2_seen, "entries": [], "papers": {}}
    r_no_paper = {**r_c2_seen, "papers": {}}
    r_copy2 = {"covered": None, "turn": None, "confirmed": None, "entries": [], "papers": p1}
    r_wrong_entry = {**r_c2_seen, "entries": [other]}

    def choose(what, rules, expect, replies, tried, note=None, **more):
        out.append(case(what, rules, expect, note, book="book", base=["e0"], replies=replies, tried=tried, **more))

    # first review, case 3
    choose("writer-tries-history-with-revoked-seen", [16], {"start": hist(DAY[:2])}, [r_c2_seen], [hist(DAY[:1])],
           "Writer a is revoked, but its seen still counts for what the new writer tries.", not_accepted=[digest(say(A, "seen", c2))])
    # first review, case 7
    choose("writer-prefers-quorum-over-longer-partial", [16], {"start": hist(DAY[:2])}, [r_c3_partial, r_c2_seen], [hist(DAY[:1])],
           "c3 has only 2q - n = 2 statements and loses to c2 which has a quorum.")
    choose("writer-prefers-higher-epoch-over-longer", [16], {"start": hist(DAY[:2])}, [r_c3_quorum, r_t1], [hist(DAY[:1])],
           "t1 is shorter than c3 but of epoch 1, so it is tried first.")
    choose("writer-does-not-mix-seen-and-turn", [16], {"start": None}, [r_mixed], [hist(DAY[:1])],
           "Two seen of epoch 0 and one turn of epoch 1 make no quorum together.")
    # first review, case 8
    choose("writer-tries-second-after-first-refused", [16], {"start": hist(DAY[:3])}, [r_c3_quorum, r_t1], [hist(DAY[:1]), hist(DAY[:2])],
           "t1 was tried and refused; the writer tries c3 next without waiting.")
    choose("writer-waits-when-nothing-new", [16], {"start": None}, [r_c3_quorum, r_t1], [hist(DAY[:1]), hist(DAY[:2]), hist(DAY[:3])],
           "Every quorum-proven history has been tried, so the writer waits.")
    # second review, case 3 (writer side)
    choose("writer-retries-on-newer-last-covered", [16], {"start": hist(DAY[:2]), "last_covered": at(10, 1)}, [r_c2_covered], [{"start": hist(DAY[:2]), "last_covered": at(9, 1)}],
           "start did not change, but last_covered advanced from 09:01 to 10:01, permitting immediate retry.")
    choose("writer-waits-when-last-covered-already-tried", [16], {"start": None, "last_covered": at(10, 1)}, [r_c2_covered, r_c1_only], [{"start": hist(DAY[:1]), "last_covered": at(9, 1)}, {"start": hist(DAY[:2]), "last_covered": at(10, 1)}])
    # second review, case 8
    choose("writer-keeps-higher-when-lower-arrives-late", [16], {"start": hist(DAY[:2])}, [r_t1, r_c3_quorum], [hist(DAY[:1])],
           "Higher-ranked t1 arrived before lower-epoch c3 and remains selected.")
    choose("writer-ignores-repeated-old-proof", [16], {"start": None}, [r_t1, r_c1_only, r_t1], [hist(DAY[:1]), hist(DAY[:2])],
           "Repeated evidence for already-tried histories triggers no immediate retry.")
    # second review, case 10 (writer side)
    choose("writer-ignores-incomplete-first-copy", [16, 17, 36], {"start": None}, [r_no_entry], [hist(DAY[:1])],
           "The first copy lacks entry 1 and proves nothing yet.")
    choose("writer-ignores-entry-without-its-record", [16, 17, 36], {"start": None}, [r_no_paper], [hist(DAY[:1])],
           "The first copy lacks the signed order named by entry 1.")
    choose("writer-accepts-completed-second-copy", [16, 17, 36], {"start": hist(DAY[:2])}, [r_no_paper, r_copy2], [hist(DAY[:1])],
           "A second copy of the same Submit supplies the missing order.")
    choose("writer-rejects-wrong-entry-for-start", [16, 17], {"start": None}, [r_wrong_entry], [hist(DAY[:1])],
           "The supplied entry does not hash to the root of c2.")
    wrong_order = {**r_copy2, "papers": {digest(ORDER): EVENT}}
    choose("writer-checks-the-name-of-a-supplied-order", [16, 17, 36], {"start": None}, [r_no_paper, wrong_order], [hist(DAY[:1])],
           "The name says order, but the record sent under that name is an event.")
    choose("writer-keeps-the-matching-order", [16, 17, 36], {"start": hist(DAY[:2])}, [r_no_paper, r_copy2, wrong_order], [hist(DAY[:1])],
           "One of the two replies has the missing order.")
    partial_head = {**head_c2, "cosigns": head_c2["cosigns"][:2]}
    choose("writer-checks-where-the-entries-begin", [12, 16, 17], {"start": None}, [{**r_no_entry, "covered": partial_head}], [hist(DAY[:1])],
           "Two members cannot cover c2. Without it the writer still needs entry 1 and the order.")
    choose("writer-tries-a-complete-copy-after-a-wrong-one", [16, 17], {"start": hist(DAY[:2])}, [r_wrong_entry, r_c2_seen], [hist(DAY[:1])],
           "The later reply has the right entry for the start.")
    elsewhere = {**r_copy2, "entries": [{**E0, "book": digest(ORDER)}], "papers": {}}
    choose("writer-keeps-its-prefix", [16, 17], {"start": hist(DAY[:2])}, [r_c2_seen, elsewhere], [hist(DAY[:1])],
           "Position 0 in another book does not replace entry 0 of this book.")
    return out


def pauses():
    cases = []

    def add(what, expect, kind, since, recorded, covered=(at(10),), pulse=3600, note=None):
        cases.append(case(what, [19], expect, note, entry=entry(5, kind, recorded, since=since, names=[called("pause")] if since else []), last_covered=list(covered), pulse_seconds=pulse))
    add("payment-in-time", OK, "post", None, at(11))
    add("payment-after-a-long-gap", WRONG, "post", None, at(11, 0, 1))
    add("payment-states-the-pause", OK, "post", at(10), at(11, 0, 1))
    add("payment-shortens-the-pause", WRONG, "post", at(10, 30), at(11, 0, 1))
    add("payment-states-a-pause-that-was-none", WRONG, "post", at(10), at(11), note="The book was never late, so no date moves.")
    add("pause-before-the-covered-checkpoint", WRONG, "post", at(9, 59), at(11, 0, 1))
    add("fast-book", OK, "post", None, at(10, 5), pulse=10)
    add("fast-book-states-300-seconds", WRONG, "post", at(10), at(10, 5), pulse=10)
    add("fast-book-after-301-seconds", WRONG, "post", None, at(10, 5, 1), pulse=10)
    add("fast-book-states-301-seconds", OK, "post", at(10), at(10, 5, 1), pulse=10)
    add("turn-at-once", OK, "turn", None, at(10, 5))
    add("turn-after-a-pause", OK, "turn", at(10), at(10, 5, 1))
    add("turn-hides-the-pause", WRONG, "turn", None, at(10, 5, 1))
    add("turn-shortens-the-pause", WRONG, "turn", at(10, 1), at(10, 30))
    late = (at(10, 30), at(10))
    add("newest-one-covered-late", OK, "post", at(10), at(11, 20), late, note="The writer did not know yet that the checkpoint of 10:30 was covered.")
    add("newest-one-covered-in-time", OK, "post", None, at(11, 20), late)
    add("pause-that-follows-from-neither", WRONG, "post", at(10, 30), at(11, 20), late)
    add("new-book", OK, "post", None, at(20), covered=())
    add("new-book-with-a-pause", WRONG, "post", at(10), at(20), covered=())
    stops = [entry(5, "turn", at(12), since=at(10), names=[called("pause")]), entry(6, "post", at(13)), entry(7, "post", at(15), since=at(14, 30), names=[called("pause", "5")])]
    next_day = entry(8, "post", at(13, day=2), since=at(12, day=2), names=[called("pause", "7")])
    four, seven = {"members": sorted([A, B, C, D]), "quorum": 3, "pulse_seconds": 3600, "silent_seconds": 600}, {"members": sorted(name("many %d" % i) for i in range(7)), "quorum": 5, "pulse_seconds": 3600, "silent_seconds": 600}
    everybody = {**four, "quorum": 4}
    for what, date, more, expect, passes, group in (
            ("date-passed-before", at(8), [], at(8), at(9, 35), four), ("date-in-the-pause", at(11), [], at(14, 30), at(16, 5), four), ("date-moves-twice", at(13), [], at(16, 30), at(18, 5), four), ("date-on-another-day", at(14, day=2), [], at(17, 30, day=2), at(19, 5, day=2), four),
            ("another-hour-after-a-day", at(14, day=2), [next_day], at(19, 30, day=2), at(21, 5, day=2), four), ("date-that-had-not-passed-yet", at(8, 45), [], at(11, 45), at(13, 20), four), ("date-that-had-just-passed", at(8, 24, 59), [], at(8, 24, 59), at(9, 59, 59), four),
            ("date-with-seven-members", at(9, 20), [], at(12, 20), at(14, 25), seven), ("date-without-a-pause", at(12), None, at(12), at(13, 35), four), ("date-when-no-member-can-be-lost", at(12), None, at(12), at(13, 5), everybody)):
        cases.append(case(what, [19], {"date": expect, "passes": passes}, date=date, entries=[] if more is None else stops + more, term=group))
    add("first-one-covered-late", OK, "post", None, at(11, 20), (at(10), None), note="The writer did not know yet that the first covered checkpoint of 10:00 was covered.")
    cases.append(case("date-after-an-unstated-silence", [19], {"date": at(9, 10), "passes": at(10, 45)}, "A silence of 3,300 seconds leaves no pause in the entries. Still, passes lies after the checkpoint of 09:55.",
                      date=at(9, 10), entries=[entry(1, "post", at(9, 55))], term=four))
    cases.append(case("date-that-passes-exactly-when-the-pause-begins", [19], {"date": at(11, 25), "passes": at(13)}, "Its waiting time of 5,700 seconds ends at 10:00, and so does the last instant before the pause. The date moves by two hours and one more.",
                      date=at(8, 25), entries=stops[:1], term=four))
    fast = {**four, "pulse_seconds": 300, "silent_seconds": 300}
    cases.append(case("date-from-a-slower-earlier-term", [19, 31], {"date": at(9), "passes": at(10, 35)}, "The quote names term 0, whose waiting time is longer than that of the present term.",
                      date=at(9), entries=[], term=fast, quoted_term=four))
    cases.append(case("date-from-a-faster-earlier-term", [19, 31], {"date": at(9), "passes": at(10, 35)}, "The waiting time of the present term is longer than that of the quoted term.",
                      date=at(9), entries=[], term=four, quoted_term=fast))
    cases.append(case("date-from-a-slower-earlier-term-across-a-pause", [19, 31], {"date": at(12), "passes": at(13, 35)}, "By the present term alone the date would have passed at 09:30, before the pause began.",
                      date=at(9), entries=[entry(5, "post", at(12), since=at(10), names=[called("pause")])], term=fast, quoted_term=four))
    write("pauses", "Whether an entry states a pause as LDG-019 asks, and how dates move under WIR-057. passes is the first recorded_at of an entry that can let the date pass, in a book with these members of its book record in term. last_covered has the instants that c of that rule can be: of the newest covered checkpoint and of the one before it.", cases)


NO_RESCUE = {"stopped": None, "rescue_round": None, "rescue_seen": None, "rescue_locked": None}


def restarts():
    history = lambda size: {"size": str(size), "root": root(DAY_NAMES[:size])}
    note = lambda term, epoch, promised, confirmed, seen: {"term": str(term), "epoch": str(epoch), "promised": str(promised), "confirmed": history(confirmed), "seen": history(seen), **NO_RESCUE}
    place = lambda term, epoch, size: {"term": str(term), "epoch": str(epoch), "size": str(size)}
    everything, now, cases = ["checkpoint", "seen", "turn"], note(0, 1, 1, 2, 2), []
    for what, elsewhere, held, covered, expect, more in (
            ("note-agrees", now, [], None, everything, None), ("note-is-older", note(0, 1, 1, 1, 2), [], None, everything, "Nothing was forgotten. The member writes the note again."),
            ("note-of-an-earlier-term", note(0, 7, 8, 4, 4), [], None, everything, None),
            ("note-of-an-earlier-epoch", note(0, 0, 0, 2, 4), [], None, everything, "The turn began with less than the member had seen before it."), ("note-of-a-later-term", note(1, 0, 0, 3, 3), [2], None, [], None), ("no-note", None, [2, 3], place(0, 2, 4), [], "It signs nothing in this term."),
            ("both-histories-are-missing", note(0, 1, 1, 3, 4), [2], None, [], None), ("confirmed-one-is-there", note(0, 1, 1, 3, 4), [2, 3], None, ["turn"], "It cannot know what it said about the longer one."),
            ("both-are-there", note(0, 1, 1, 3, 4), [2, 3, 4], None, everything, None), ("only-seen-one-was-forgotten", note(0, 1, 1, 2, 3), [2], None, ["turn"], None), ("only-a-promise-was-forgotten", note(0, 1, 2, 2, 2), [2], None, everything, None),
            ("epoch-was-forgotten", note(0, 2, 2, 3, 3), [2], None, [], None),
            ("covered-one-as-long-as-seen", note(0, 1, 1, 3, 4), [2], place(0, 1, 4), everything, None), ("covered-one-is-too-short", note(0, 1, 1, 3, 4), [2], place(0, 1, 3), [], None),
            ("covered-one-of-a-later-epoch", note(0, 1, 1, 3, 4), [2], place(0, 2, 3), everything, None), ("covered-one-of-the-promised-epoch", note(0, 1, 2, 3, 4), [2], place(0, 2, 3), [], None),
            ("covered-one-before-the-promised-epoch", note(0, 1, 3, 3, 4), [2], place(0, 2, 4), [], None), ("covered-one-of-an-earlier-epoch", note(0, 1, 1, 3, 4), [2], place(0, 0, 4), [], None),
            ("covered-one-of-a-later-term", note(0, 1, 5, 3, 4), [2], place(1, 0, 4), everything, None)):
        stored = note(1, 0, 0, 2, 2) if what == "note-of-an-earlier-term" else now
        cases.append(case(what, [11], {"may_sign": expect}, more, stored=stored, note_elsewhere=elsewhere, held=[history(n)["root"] for n in held], covered=covered))
    stopped = {**now, "stopped": history(3)}
    by_round = lambda number, locked=None: {**note(0, 0, 0, 0, 0), "rescue_round": str(number), "rescue_seen": digest(rescued(G_LINE, at(11, 1))), "rescue_locked": locked and {"round": str(locked), "book_record": digest(rescued(G_LINE, at(11, 1)))}}
    round_only, blank = ["rescue", "rescue-seen"], note(0, 0, 0, 0, 0)
    for what, stored, elsewhere, held, covered, expect, more, *accepted in (
            ("stop-was-not-forgotten", stopped, stopped, [], None, ["stop"], None), ("stop-was-forgotten", now, stopped, [2, 3], None, ["stop"], "It knows from the note that it agreed to a rescue, and holds this history."), ("stop-was-forgotten-with-its-history", now, stopped, [2], None, [], None),
            ("stop-was-forgotten-and-a-later-epoch-is-covered", now, stopped, [2], place(0, 2, 4), [], "Only what belongs to a later term opens the way again."), ("stop-was-forgotten-and-the-rescue-is-valid", now, stopped, [2], place(1, 0, 3), everything, "covered is the start of the new term."),
            ("round-was-forgotten", blank, by_round(457, 456), [], None, round_only, "It goes on with the round and the lock of the note."), ("place-lost-the-stop", stopped, now, [2, 3], None, [], "The note at the place is an older one of this member.", stopped),
            ("place-lost-the-round", by_round(457, 456), by_round(456, 456), [], None, [], None, by_round(457, 456)), ("place-lost-the-lock", by_round(457, 456), by_round(457), [], None, [], None, by_round(457, 456))):
        cases.append(case(what, [11, 60 if "stop" in what else 61], {"may_sign": expect}, more, stored=stored, note_elsewhere=elsewhere, held=[history(n)["root"] for n in held], covered=covered, **({"accepted": accepted[0]} if accepted else {})))
    for what, local, previous, permissions, rule, detail in (
            ("stop-stored-before-note", stopped, now, ["stop"], 60, "The member writes the stored stop again. It cannot sign an ordinary checkpoint in this term."),
            ("first-round-stored-before-note", by_round(457), blank, round_only, 61, "The standby member goes on with the stored round."),
            ("later-term-stored-before-note", note(1, 0, 0, 0, 0), stopped, everything, 60, "The stop belongs to the old term. Storage is already in the new one.")):
        cases.append(case(what, [11, rule], {"may_sign": permissions}, detail,
                          stored=local, note_elsewhere=previous, accepted=previous, held=[], covered=None))
    cases.append(case("covered-checkpoint-of-the-same-later-term-is-too-short", [11, 21], {"may_sign": []}, "The member was in term 1 and saw size 4, so a covered checkpoint of size 3 in term 1 does not suffice.",
                      stored=now, note_elsewhere=note(1, 0, 0, 3, 4), held=[history(2)["root"]], covered=place(1, 0, 3)))
    cases.append(case("covered-checkpoint-of-the-same-later-term-reaches-seen", [11, 21], {"may_sign": everything},
                      stored=now, note_elsewhere=note(1, 0, 0, 3, 4), held=[history(2)["root"]], covered=place(1, 0, 4)))
    # Two histories of length 2, and two writers of epoch 1. subject is the digest of that record.
    other_entry = {**E1, "nonce": "other"}
    left, right = head(DAY[:2], R1, at(10, 1)), head([E0, other_entry], R1, at(10, 1))
    seen_left, seen_right = history(2), {"size": "2", "root": root([digest(E0), digest(other_entry)])}
    first = head(DAY[:1], R0, at(9, 1))
    turn_a, turn_b = turn(DAY[:2], at(10, 30), writer=A, covered=at(10, 1)), turn(DAY[:2], at(10, 30), writer=B, covered=at(10, 1))

    def noted(term, epoch, promised, confirmed, seen, record):
        return {"term": str(term), "epoch": str(epoch), "promised": str(promised), "confirmed": confirmed, "seen": seen, "subject": digest(record), **NO_RESCUE}

    own, other = noted(0, 0, 0, seen_left, seen_left, left), noted(0, 0, 0, seen_right, seen_right, right)
    wanted, foreign = noted(0, 0, 1, seen_left, seen_left, turn_a), noted(0, 0, 1, seen_left, seen_left, turn_b)
    opening = noted(0, 0, 0, history(0), history(1), first)
    none_left = []
    cases.append(case("signed-checkpoint-and-the-other-history", [11], {"may_sign": []}, "The signed checkpoint is in storage. The place has the other one of the same length, and the member holds only the signed history.",
                      stored=own, note_elsewhere=other, held=[seen_left["root"]], covered=None))
    cases.append(case("two-turns-of-one-epoch", [11], {"may_sign": []}, "Same term, epoch, promise and length. The subject is the other writer. The member holds none of the entries, so today's rule would let it sign and this one does not.",
                      stored=wanted, note_elsewhere=foreign, held=none_left, covered=None))
    cases.append(case("crash-between-store-and-note", [11], {"may_sign": everything}, "The turn is stored and the place still has the note this member wrote. held is empty, so calling that note newer would allow nothing.",
                      stored=wanted, note_elsewhere=own, held=none_left, covered=None, accepted=own))
    cases.append(case("crash-same-length-other-checkpoint", [11], {"may_sign": everything}, "Another checkpoint of the same length is stored, and the place still has the note that this member wrote last. Nobody else has written there since, so nothing was forgotten.",
                      stored=other, note_elsewhere=own, held=none_left, covered=None, accepted=own))
    cases.append(case("older-note-never-accepted", [11], {"may_sign": []}, "The promise on the place is lower, and the subject is not the note this member remembers.",
                      stored=wanted, note_elsewhere=other, held=[seen_left["root"]], covered=None, accepted=own))
    cases.append(case("place-went-back", [11], {"may_sign": []}, "The place was restored from a backup and has the first note again. The member holds everything, but nobody knows which notes the place lost.",
                      stored=wanted, note_elsewhere=opening, held=[seen_left["root"], opening["confirmed"]["root"], opening["seen"]["root"]], covered=None, accepted=own))
    cases.append(case("place-and-storage-went-back-together", [11], {"may_sign": []}, "Both have the first note again, but the member still knows a later one that it wrote.",
                      stored=opening, note_elsewhere=opening, held=[seen_left["root"], opening["confirmed"]["root"], opening["seen"]["root"]], covered=None, accepted=own))
    cases.append(case("place-lost-the-note-of-the-same-length", [11], {"may_sign": everything}, "The note at the place names an earlier checkpoint with the same numbers. That is no older note, and the member holds its histories.",
                      stored=own, note_elsewhere=noted(0, 0, 0, seen_left, seen_left, first), held=[seen_left["root"]], covered=None, accepted=own))
    cases.append(case("one-number-lower-and-one-higher", [11], {"may_sign": everything}, "The epoch at the place is higher and the promise lower. That is newer, not older: another copy has gone on, and this member holds what it signed.",
                      stored=noted(0, 0, 2, seen_left, seen_left, turn_a), note_elsewhere=noted(0, 1, 1, seen_right, seen_right, right), held=[seen_left["root"], seen_right["root"]], covered=None, accepted=noted(0, 0, 2, seen_left, seen_left, turn_a)))
    def leaves(name, accepted, spot, want, answer, yes, afterwards, note=None, reached=True):
        cases.append(case(name, [11], {"leaves": yes, "place": afterwards}, note, accepted=accepted, place=spot, wanted=want, answer=answer, reached=reached))
    leaves("lost-answer-sees-own-note", own, wanted, wanted, "lost", True, wanted)
    leaves("lost-answer-note-not-confirmed", own, wanted, wanted, "lost", False, wanted,
           "The new note is visible, but the place cannot confirm that it is durable. Keep the signature back.", False)
    leaves("lost-answer-sees-foreign-note", own, foreign, wanted, "lost", False, foreign)
    leaves("lost-answer-sees-its-last-note", own, own, wanted, "lost", True, wanted, "The write did not happen. The place still has the last note, so the member writes the new one.")
    initial = {**blank, "subject": None}
    leaves("first-note-on-empty-place", None, None, initial, "known", True, initial)
    leaves("first-note-place-already-taken", None, own, initial, "known", False, own)
    leaves("first-seen-after-consent", initial, initial, opening, "known", True, opening)
    locked = by_round(456, 456)
    locked["subject"] = locked["rescue_seen"]
    leaves("consent-cannot-replace-an-active-lock", None, locked, {**initial, "term": "1"}, "known", False, locked,
           "A standby member still voting in term 0 needs a separate place for its first note in term 1.")
    leaves("second-copy-of-a-writer", opening, own, own, "known", True, own, "The other copy already wrote this checkpoint. The statement is the same, so this copy signs it too.")
    leaves("place-cannot-be-reached", own, wanted, wanted, "known", False, wanted, "The wanted note is there, and the place cannot be reached, so the signature stays.", False)
    write("restarts", "What a member may sign after a start, and when a signature may leave during a replace. stored is what its storage says in the form of the note, and note_elsewhere is the note outside this storage. held has the roots of the histories of which it has all entries, "
          "and covered is a covered checkpoint of which it has all entries, or null. accepted is the last note the member wrote or accepted, or null before its first. When accepted is absent, use note_elsewhere if it is older than stored under LDG-011, and stored otherwise. place and wanted are the note at the place and the note it wants to write. answer is lost or known. reached is false if the place is unreachable or cannot confirm a durable result. subject is the digest of the checkpoint or the turn.", cases)


def ready(record, history, who, held="0", checked=None):
    return [say(x, "ready", record, history, ready_from={"held": held, "checked": checked or held}) for x in who]


def member_changes():
    new, end = next_term(DAY[:3])
    history, cases = {"size": "3", "root": root(DAY_NAMES[:3])}, []

    def add(what, rules, expect, note=None, record=new, last=None, agreed=None, prepared=None):
        cases.append(case(what, rules, expect, note, old="first", new=record, entry=last or {**end, "records": [digest(record)]}, history=history,
                          consents=agreed or consents(record), ready=prepared or ready(record, history, record["members"])))
    add("one-member-replaced", [20], OK)
    group = [name("next %d" % i) for i in range(4)]
    fresh = {**new, "issuer": group[0], "writers": group[:2], "members": sorted(group)}
    add("nobody-stays", [20, 21], OK, "The two groups have no member in common. Three present members agree as well.", record=fresh, agreed=consents(fresh) + consents(fresh, [A, B, C]))
    add("nobody-stays-and-too-few-agree", [20], NOT_YOU, record=fresh, agreed=consents(fresh) + consents(fresh, [A, B]))
    add("new-member-did-not-consent", [1, 20], NOT_YOU, agreed=consents(new, [B, C, D]))
    add("consent-to-another-record", [1, 20], WRONG, agreed=consents(new, [B, C]) + consents(FIRST, [NEW]))
    add("new-member-not-ready", [20], MISSING, prepared=ready(new, history, [A, B, C]))
    add("ready-for-a-shorter-history", [20], WRONG, prepared=ready(new, history, [A, B, C]) + ready(new, {"size": "2", "root": root(DAY_NAMES[:2])}, [NEW]))
    change = {**new, "nonce": "another"}
    for what, last in (("record", say(NEW, "ready", change, history, ready_from={"held": "0", "checked": "0"})), ("root", ready(new, {**history, "root": name("x")}, [NEW])[0]), ("epoch", {**ready(new, history, [NEW])[0], "epoch": "1"}), ("size", {**ready(new, history, [NEW])[0], "size": "2"}),
                       ("statement", say(NEW, "seen", new, history))):
        add("ready-with-another-" + what, [9, 20], WRONG, prepared=ready(new, history, [A, B, C]) + [last])
    add("record-of-another-book", [1, 20], WRONG, record={**new, "book": name("x")})
    add("one-new-member-started-from-a-state", [20, 42], OK, prepared=ready(new, history, [A, B, C]) + ready(new, history, [NEW], "2"))
    add("too-few-checked-every-entry", [9, 20], NOT_YOU, "They have the entries, and began to compute the state at position 2.", prepared=ready(new, history, [A, B]) + ready(new, history, [C, NEW], "0", "2"))
    add("somebody-else-checked-every-entry", [9, 20], NOT_YOU, "The third complete statement is not from a new member.", prepared=ready(new, history, [A, B, D]) + ready(new, history, [C, NEW], "0", "2"))
    add("too-few-hold-every-entry", [20, 42], NOT_YOU, prepared=ready(new, history, [A, B]) + ready(new, history, [C, NEW], "2"))
    add("entered-too-late", [20], NOT_NOW, last={**end, "recorded_at": at(13)})
    add("term-skipped", [1, 20], WRONG, record={**new, "term": "2"})
    add("another-term-before", [1, 20], WRONG, record={**new, "previous": name("x")})
    add("quorum-too-small", [2, 20], FORM, record={**new, "quorum": 2})
    add("entry-names-another-record", [20], WRONG, last={**end, "records": [name("x")]})
    # Standby members: a light replacement with working keys, and what needs identity keys (LDG-059)
    spare = book_record(standby=RESERVE, standby_quorum=4, replace_seconds=604800, rescue_seconds=259200, nonce="spare")
    base = dict(book=digest(spare), previous=digest(spare), term="1", standby=RESERVE[1:], standby_quorum=4, replace_seconds=604800, rescue_seconds=259200, enter_by=at(13, day=9), issued_at=at(11, 30, day=9), nonce="spare-2")

    def swap(what, expect, note=None, old="spare", who=None, keys="working", rules=(20, 59), prepared=None, **change):
        record = book_record(**{**base, "members": sorted([A, B, C, RESERVE[0]]), **change})
        agreed = consents(record, who or sorted({*record["writers"], *record["members"]} - {A}))
        cases.append(case(what, list(rules), expect, note, old=old, new=record, entry=entry(3, "members", at(12, day=9), record["book"], records=[digest(record)]), history=history, consents=agreed, ready=prepared(record) if prepared else ready(record, history, record["members"]),
                          **({"working": [digest(record), *map(digest, agreed)]} if keys == "working" else {})))
    everyone = lambda record_standby, *members: sorted({*members, *record_standby} - {A})
    swap("silent-member-replaced-with-working-keys", OK, "d gives its place to the first standby member. The other standby members need not agree again.")
    already = {**spare, "writers": [A, D, B, RESERVE[0]]}
    overlap = dict(old=already, book=digest(already), previous=digest(already))
    swap("standby-already-a-writer", OK, "After taking d's place the promoted writer occurs twice. Keep the first place.", writers=[A, RESERVE[0], B], **overlap)
    swap("keep-the-later-place-of-the-promoted-writer", NOT_YOU, "Moving b ahead of the promoted writer needs identity keys.", writers=[A, B, RESERVE[0]], **overlap)
    swap("light-replacement-without-the-promoted-member", NOT_YOU, who=[B, C])
    swap("light-replacement-by-two-of-four", NOT_YOU, "A light change still needs the quorum of the present members.", who=[B, RESERVE[0]])
    five = book_record(standby=RESERVE, standby_quorum=4, replace_seconds=604800, rescue_seconds=259200, members=sorted([A, B, C, D, NEW]), writers=[A, B, C], nonce="five")
    of_five = dict(old=five, book=digest(five), previous=digest(five), members=sorted([A, B, C, NEW, RESERVE[0]]), writers=[A, B, C], who=[B, C, RESERVE[0]])
    swap("second-silent-member-stays-for-now", OK, "Quorum is 3 of 5, and d and the new member are both silent. Nobody who stays has to agree again, so one after the other can go.", prepared=lambda r: ready(r, history, [A, B, C, RESERVE[0]]), **of_five)
    swap("promoted-member-is-not-ready", MISSING, prepared=lambda r: ready(r, history, [A, B, C]), **of_five)
    swap("too-few-have-checked-everything-for-a-light-replacement", NOT_YOU, prepared=lambda r: ready(r, history, [A, RESERVE[0]]), **of_five)
    swap("second-silent-member-blocks-an-ordinary-change", NOT_YOU, "With identity keys and more changes everybody has to agree again.", rules=(1, 20, 59), keys="identity", **{**of_five, "replace_seconds": 86400})
    swap("silent-writer-replaced-with-working-keys", OK, "The promoted one takes its place among the writers.", members=sorted([A, C, D, RESERVE[0]]), writers=[A, RESERVE[0]])
    swap("two-members-replaced-with-working-keys", NOT_YOU, members=sorted([A, B, *RESERVE[:2]]), standby=RESERVE[2:])
    swap("silent-member-becomes-a-standby-member-with-working-keys", NOT_YOU, standby=sorted([D, *RESERVE[1:]]))
    swap("outsider-with-working-keys", NOT_YOU, members=sorted([A, B, C, NEW]), standby=RESERVE)
    swap("shorter-wait-with-working-keys", NOT_YOU, replace_seconds=86400)
    swap("another-quorum-of-the-standby-members-with-working-keys", NOT_YOU, standby_quorum=5)
    swap("writers-in-another-order-with-working-keys", NOT_YOU, "Another writer would come first.", writers=[B, A], issuer=B, who=[A, C, RESERVE[0]])
    small = dict(book=GB, previous=GB, standby_quorum=3)
    swap("no-standby-member-can-be-spared", FORM, "The change would leave three of four.", old="guarded", standby=RESERVE[1:4], **small)
    swap("replacement-and-more-standby-members-with-working-keys", NOT_YOU, old="guarded", standby=RESERVE[1:6], **small)
    swap("replacement-and-more-standby-members-with-identity-keys", OK, "An ordinary change of members does both at once.", old="guarded", keys="identity", who=everyone(RESERVE[1:6], B, C, RESERVE[0]), standby=RESERVE[1:6], **small)
    swap("new-standby-member-did-not-consent", NOT_YOU, old="guarded", keys="identity", who=everyone(RESERVE[1:5], B, C, RESERVE[0]), rules=(1, 20, 59), standby=RESERVE[1:6], **small)
    swap("replaced-member-comes-back-as-a-standby-member", OK, "It agreed with its identity key.", keys="identity", who=everyone([D, *RESERVE[1:]], B, C, RESERVE[0]), standby=sorted([D, *RESERVE[1:]]))
    swap("replaced-member-comes-back-without-its-consent", NOT_YOU, keys="identity", who=everyone(RESERVE[1:], B, C, RESERVE[0]), standby=sorted([D, *RESERVE[1:]]))
    swap("rescue-record-in-an-ordinary-change", WRONG, "A record of a rescue is never entered.", old="guarded", keys="identity", who=everyone(RESERVE[1:6], B, C, RESERVE[0]), rules=(20, 61), standby=RESERVE[1:6], enter_by=None, rescue=rescued(G_LINE, at(11, 1))["rescue"], **small)
    write("member-changes", "What a present member checks before it accepts an entry that ends its term. history is the one before this entry. All signatures are good. working lists the digests of the records that only a working key signed. All others are signed with identity keys.", cases, {"first": FIRST, "spare": spare, "guarded": GUARDED})


# A book with standby members that lost its quorum: b and d are gone for good (LDG-059 to LDG-061)
RESERVE = sorted(name("standby %d" % i) for i in range(7))
GUARDED = book_record(standby=RESERVE[:4], standby_quorum=3, replace_seconds=604800, rescue_seconds=259200, nonce="book-r")
GB = digest(GUARDED)
G_BANK, G_CASH = paid_in(BANK, BUYER, 5000, GB), paid_in(CASH, FRIEND, 100, GB)
G0, G1, G2 = {**E0, "book": GB, "records": [digest(G_BANK)]}, {**E1, "book": GB}, {**E2, "book": GB}
G_LINE = [G0, G1, G2]
G_SEALS = [head(G_LINE[:n], rows, when, book=GB) for n, rows, when in ((1, R0, at(9, 1)), (2, R1, at(10, 1)), (3, R2, at(11, 1)))]
ROUND, BEGINS = 456, at(12, day=4)  # each round has 600 seconds, the first one began at 08:00 on the first day, and this one belongs to the first standby member
BY_HAND = dict(book=GB, previous=GB, term="1", standby=RESERVE[:4], standby_quorum=3, replace_seconds=604800, rescue_seconds=259200)


def place(line):
    return {"size": str(len(line)), "root": root([digest(e) for e in line])}


def rescued(line, last, old=(A, C), **k):
    """The book record of a rescue: the old members that are left and two standby members, without any more standby members."""
    return book_record(**{**dict(book=GB, previous=GB, term="1", writers=[A, C], members=sorted([A, C, *RESERVE[:2]]), rescue={"from": place(line), "last_covered": last, "old_members": sorted(old)}, nonce="rescue", issued_at=at(11, 50, day=4)), **k})


def for_rescue(statement, record, line, who, number=0, when=BEGINS):
    """Statements about a rescued book record. number is the epoch for stop, and the round for the other two."""
    return [say(x, statement, record, place(line), term="0", epoch=str(number), issued_at=when) for x in who]


def rescue_proof(record, line, old=(A, C), standby=RESERVE[:3], number=ROUND, planned=False):
    return {"old_cosigns": for_rescue("stop", record, line, old), "standby_cosigns": for_rescue("rescue", record, line, standby, number), "entry": line[-1] if planned else None, "tiles": path([digest(e) for e in line], len(line) - 1) if planned else None}


G_NEXT = {**E3, "book": GB, "records": [digest(G_CASH)], "recorded_at": at(12, 10, day=4), "since": at(11, 1), "names": by_name(called("pause"), called(CASH))}  # the first entry after the rescue
R_NEXT = [balance(BUYER, "free", 3800), balance(MAKER, "free", 1150), balance(FRIEND, "free", 100), balance("own", "free", -5050), name_row(BANK, 0), name_row(CASH, 3), name_row("pause", 3), SPENT_ROW]


def after_rescue(record, proof, line=G_LINE, who=(A, C, RESERVE[0]), agreed=None, **k):
    """A certificate for the first entry of the term that this rescue began."""
    first = {**G_NEXT, "position": str(len(line))}
    entries = line + [first]
    checkpoint = head(entries, R_NEXT, at(12, 11, day=4), term=1, book=GB)
    return {"type": "wwap.certificate", "version": 1, "book": GB, "terms": [{"record": GUARDED, "consents": consents(GUARDED), "proof": None}, {"record": record, "consents": agreed or consents(record), "proof": proof}],
            "head": {"turn": None, "checkpoint": checkpoint, "cosigns": all_say(who, "checkpoint", checkpoint)}, "entries": [{"entry": first, "tiles": path([digest(e) for e in entries], len(line))}], **k}


def planned_change(line=G_LINE, when=at(12)):
    """An ordinary change of members that the book was about to make when it lost its quorum."""
    record = book_record(**BY_HAND, members=sorted([A, B, C, NEW]), enter_by=at(13), nonce="planned", issued_at=at(11, 30))
    return record, entry(len(line), "members", when, GB, records=[digest(record)])


def rescues():
    """Old member c and one standby member are asked. The other old member that is left is a, the first writer."""
    b3, b2, b1 = rescued(G_LINE, at(11, 1)), rescued(G_LINE[:2], at(10, 1), nonce="rescue-2"), rescued(G_LINE[:1], at(9, 1), nonce="rescue-1")
    planned, end = planned_change()
    c1, c2, c3 = G_SEALS
    records = {"book": GUARDED, "without": book_record(nonce="book-w"), "g0": G0, "g1": G1, "g2": G2, "end": end, "from-bank": G_BANK, "from-cash": G_CASH, "order": ORDER, "event": EVENT, "c1": c1, "c2": c2, "c3": c3,
               "rescue-3": b3, "rescue-2": b2, "rescue-1": b1, "planned": planned}
    full, cases = lambda x: records[x] if isinstance(x, str) else x, []
    STOP, NOBODY, now = {"statement": "stop"}, BUSY, lambda n: {"confirmed": str(n)}
    look = lambda c, when, entries, expect, **k: {"do": "checkpoint", "checkpoint": c, "at": when, "entries": entries, **k, "expect": expect}
    show = lambda c, who, expect: {"do": "show", "checkpoint": c, "cosigns": all_say(who, "seen", full(c)), "expect": expect}
    cover = lambda c, expect: {"do": "cover", "checkpoint": c, "cosigns": all_say((A, B, D), "checkpoint", full(c)), "expect": expect}
    turned = lambda t, expect, entries=(): {"do": "turned", "turn": t, "cosigns": all_say((A, B, D), "turn", t), "entries": list(entries), "expect": expect}
    ask = lambda t, when, expect: {"do": "ask-turn", "turn": t, "at": when, "entries": [], "passed": None, "contradiction": None, "signed_by": [t["writer"]], "proof": [], "expect": expect}

    def stop(record, line, expect, when=BEGINS, person=True, entries=(), **k):
        return {"do": "stop", "book_record": record, "from": place(line), "at": when, "person": person, "entries": list(entries), **k, "expect": expect}

    def old(what, rules, steps, note=None, **k):
        cases.append(story(what, rules, steps, note, **{**dict(member=C, book="book", holds=["g0", "g1", "g2"], covered=at(11, 1)), **k}))
    # An old member
    agrees = stop("rescue-3", G_LINE, STOP)
    old("old-member-agrees", [9, 60, 61], [agrees])
    old("repeated-stop-with-another-history", [9, 60], [
        agrees, stop("rescue-3", G_LINE[:2], WRONG, person=False), agrees],
        "A repeated stop still names the same history as the book record.")
    old("nobody-has-confirmed", [60], [stop("rescue-3", G_LINE, NOBODY, person=False), stop("rescue-3", G_LINE, NOBODY, when=at(12, day=6), person=False), stop("rescue-3", G_LINE, STOP, when=at(12, day=6)), stop("rescue-3", G_LINE, STOP, when=at(13, day=6), person=False)],
        "However long the quorum is missing, the program signs nothing by itself. Once the statement was sent, it stands.")
    second = rescued(G_LINE, at(11, 1), nonce="rescue-x")
    old("each-record-needs-a-person-of-its-own", [60], [agrees, stop(second, G_LINE, NOBODY, person=False), stop(second, G_LINE, STOP)])
    old("before-the-shortest-time", [60], [stop("rescue-3", G_LINE, NOT_NOW, when=at(11, 0, 59, day=4)), stop({**b3, "issued_at": at(11, 1, day=4)}, G_LINE, STOP, when=at(11, 1, day=4))], "rescue_seconds is 259,200, and the newest covered checkpoint is of 11:01 on the first day.")
    old("nothing-was-ever-covered", [60, 61], [stop(rescued([], None), [], NOT_NOW, when=at(7, 59, 59, day=4)), stop(rescued([], None, issued_at=at(8, day=4)), [], STOP, when=at(8, day=4))], "Then the time runs from issued_at of the book record.", holds=[], covered=None)
    old("record-from-the-future", [60], [stop({**b3, "issued_at": at(12, 5, 1, day=4)}, G_LINE, NOT_NOW), stop({**b3, "issued_at": at(12, 5, day=4)}, G_LINE, STOP)])
    old("book-without-standby-members", [60], [stop("rescue-3", G_LINE, NOT_YOU)], book="without")
    seven = book_record(members=sorted([A, B, C, D, NEW, FRIEND, MAKER]), quorum=5, writers=[A, B, C], standby=RESERVE[:4], standby_quorum=3, replace_seconds=604800, rescue_seconds=259200, nonce="seven")
    of_seven = lambda *who: rescued([], None, who, book=digest(seven), previous=digest(seven))
    old("too-few-old-members", [60, 61], [stop(of_seven(A, C), [], NOT_YOU), stop(of_seven(A, C, D), [], STOP)], "Quorum is 5 of 7, so a rescue needs 3 old members. All 4 standby members together change nothing about this.", book=seven, holds=[], covered=None)
    old("record-does-not-name-this-old-member", [60], [stop(rescued(G_LINE, at(11, 1), (A, D)), G_LINE, WRONG)])
    old("names-an-old-member-that-was-none", [61], [stop(rescued(G_LINE, at(11, 1), (C, STRANGER)), G_LINE, NOT_YOU)])
    old("rescue-changes-the-rules", [61], [stop(rescued(G_LINE, at(11, 1), rules={**RULES, "entries_per_day": 2000}), G_LINE, NOT_YOU)])
    old("rescue-adds-a-stranger", [61], [stop(rescued(G_LINE, at(11, 1), members=sorted([A, C, RESERVE[0], STRANGER])), G_LINE, NOT_YOU)])
    old("rescue-of-another-term", [61], [stop({**b3, "term": "2"}, G_LINE, WRONG), stop({**b3, "previous": name("x")}, G_LINE, WRONG)])
    old("record-and-history-do-not-fit", [61], [stop(rescued(G_LINE[:2], at(10, 1)), G_LINE, WRONG)])
    old("record-hides-the-newest-covered-checkpoint", [61], [stop(rescued(G_LINE, at(10, 1)), G_LINE, WRONG)], "The histories agree, and last_covered is an hour too early.")
    seen = [look("c2", at(10, 1), ["g0", "g1"], SEEN), show("c2", (A, C, D), YES), cover("c2", now(2)), look("c3", at(11, 1), ["g2"], SEEN), show("c3", (A, C, D), YES)]
    begin = dict(holds=[], covered=None)
    proof_2, proof_3 = {"checkpoint": c2, "cosigns": all_say((A, B, D), "checkpoint", c2)}, {"checkpoint": c3, "cosigns": all_say((A, C, D), "seen", c3)}
    old("leaves-out-what-this-member-confirmed", [60], seen + [stop("rescue-2", G_LINE[:2], {**NOT_NOW, "sends": {"covered": proof_2, "turn": None, "confirmed": proof_3, "entries": [G2], "papers": {digest(EVENT): EVENT}}}), stop(rescued(G_LINE, at(10, 1)), G_LINE, STOP)],
        "Nobody has to confirm the refusal, because it signs nothing. With what the member sends, the others can propose the longer history.", **begin)
    old("leaves-out-what-was-covered", [60], [stop("rescue-2", G_LINE[:2], behind()), stop("rescue-3", G_LINE, STOP)])
    only_two = dict(holds=["g0", "g1"], covered=at(10, 1))
    longer = rescued(G_LINE, at(10, 1))
    more = lambda expect, who, statement="seen", **k: stop(longer, G_LINE, expect, **{**dict(entries=["g2"], proof=all_say(who, statement, c3)), **k})
    old("longer-history-needs-a-proof", [60], [more(MISSING, (A, D), entries=[]), more(MISSING, ()), more(MISSING, (A,)), more(MISSING, (A, STRANGER)), more(STOP, (A, D))], "2q - n is 2 here, so one of the two statements is from an honest member.", **only_two)
    old("covered-history-proves-itself", [60], [cover("c3", now(2)), stop("rescue-3", G_LINE, STOP, entries=["g2"])], **only_two)
    old("state-differs-from-the-one-that-the-checkpoint-states", [10, 60], [stop("rescue-3", G_LINE, WRONG, papers=["from-bank", "order", "event", {**c3, "state": state(R1)}])])
    next_seal = head(G_LINE + [{**E3, "book": GB, "records": [digest(G_CASH)]}], R3, at(12, 1), book=GB)
    t1 = turn(G_LINE, at(12, 2), covered=at(11, 1), book=GB)
    old("no-ordinary-statement-after-stop", [11, 60], [agrees, look(next_seal, at(12, 1), [{**E3, "book": GB, "records": [digest(G_CASH)]}], ENDED), show(c3, (A, B, C), ENDED), ask(t1, at(12, 2), ENDED), stop("rescue-3", G_LINE, STOP)])
    old("later-one-extends-the-first", [60], [stop("rescue-2", G_LINE[:2], STOP), stop("rescue-1", G_LINE[:1], behind()), stop(longer, G_LINE, STOP, entries=["g2"], proof=all_say((A, D), "seen", c3))], **only_two)
    unproven = [look("c1", at(9, 1), ["g0"], SEEN), show("c1", (A, B, C), YES), cover("c1", now(1)), look("c2", at(10, 1), ["g1"], SEEN), show("c2", (A, C, D), YES), stop(rescued(G_LINE[:2], at(9, 1)), G_LINE[:2], STOP)]
    old("turn-takes-the-place-of-the-first", [16, 60], unproven + [stop("rescue-1", G_LINE[:1], behind(c1, confirmed=c2, entries=[G1], papers={digest(ORDER): ORDER})), turned(turn(G_LINE[:1], at(10, 20), covered=at(9, 1), book=GB), now(1)), stop("rescue-1", G_LINE[:1], STOP)],
        "Nothing covered the second entry. A valid turn for a higher epoch began without it, so a rescue can too.", **begin)
    in_epoch_1 = turn(G_LINE[:2], at(10, 20), covered=at(9, 1), book=GB)
    old("turn-with-the-same-history", [16, 60], unproven + [turned(in_epoch_1, now(2)), stop("rescue-1", G_LINE[:1], {**NOT_NOW, "sends": {"covered": {"checkpoint": c1, "cosigns": all_say((A, B, D), "checkpoint", c1)}, "turn": {"record": in_epoch_1, "cosigns": all_say((A, B, D), "turn", in_epoch_1)},
                                                                                                                                              "confirmed": None, "entries": [G1], "papers": {digest(ORDER): ORDER}}})],
        "The turn proves the longer history, so the answer has it with its statements.", **begin)
    wanted = {"next_book": "planned", "consents": consents(planned), "ready": ready(planned, place(G_LINE), planned["members"])}
    ends = lambda record, expect, **k: stop(record, G_LINE + [end], expect, **{**dict(entries=["end"], proof=all_say((A, D), "seen", head(G_LINE + [end], R2_AT_NOON, at(12, 1), book=GB))), **wanted, **k})
    old("planned-change-is-completed", [60, 61], [ends(rescued(G_LINE + [end], at(11, 1)), WRONG), ends("planned", STOP)], "The change can already be covered where nobody can see it. Another book record for the same term would then contradict it.")
    old("planned-change-without-a-consent", [60, 61], [ends("planned", MISSING, consents=wanted["consents"][1:]), ends("planned", STOP)])
    # The book was about to replace d with working keys, because the identity of d has forked, and then lost b too
    roomy = book_record(standby=RESERVE, standby_quorum=4, replace_seconds=604800, rescue_seconds=259200, nonce="spare")
    S = digest(roomy)
    s_bank = paid_in(BANK + "b", BUYER, 5000, S)
    s_line = [{**E0, "book": S, "records": [digest(s_bank)], "names": [called(s_bank["name"])]}, {**E1, "book": S}, {**E2, "book": S}]
    swap = book_record(book=S, previous=S, term="1", members=sorted([A, B, C, RESERVE[0]]), standby=RESERVE[1:], standby_quorum=4, replace_seconds=604800, rescue_seconds=259200, enter_by=at(13), issued_at=at(11, 30), nonce="spare-2")
    s_done = s_line + [entry(3, "members", at(12), S, records=[digest(swap)])]
    records.update({"roomy": roomy, "s-bank": s_bank, "swap": swap}, **{"s%d" % n: e for n, e in enumerate(s_done)})
    agreed_swap = consents(swap, [B, C, RESERVE[0]])
    by_light = {"next_book": "swap", "consents": agreed_swap, "ready": ready(swap, place(s_line), [A, C, RESERVE[0]]), "working": [digest(swap), *map(digest, agreed_swap)]}
    in_roomy = dict(book="roomy", holds=["s0", "s1", "s2"])
    s_seen = all_say((A, C), "seen", head(s_done, R2_AT_NOON, at(12, 1), book=S))
    ends_light = lambda expect, **k: stop("swap", s_done, expect, **{**dict(entries=["s3"], proof=s_seen), **by_light, **k})
    old("planned-light-replacement-is-completed", [59, 60], [ends_light(MISSING, consents=agreed_swap[1:]), ends_light(STOP)], "Consents of b, c and the promoted member with working keys are enough. The other standby members did not agree again.", **in_roomy)
    left_out = head(G_LINE, R2, at(11, 1), book=GB)
    late = {**E3, "book": GB, "records": [digest(G_CASH)]}
    returns = lambda record, line, expect, entries=(), **k: {"do": "rescued", "book_record": record, "consents": consents(full(record)), "proof": rescue_proof(full(record), line), "entries": list(entries), **k, "expect": expect}
    old("old-member-returns-after-the-rescue", [21, 24, 60], [returns("rescue-3", G_LINE, now(3), ["g2"]), look("c3", at(11, 1), [], ENDED), ask(turn(G_LINE, at(12, 2), covered=at(11, 1), book=GB), at(12, 2), ENDED), cover("c3", ENDED), cover(next_seal, CONFLICT), returns(second, G_LINE, CONFLICT)],
        "It takes part in nothing more. A covered history that the rescue left out, and a second rescue, prove a fault.", member=D, **only_two)
    old("old-member-returns-after-a-completed-light-replacement", [21, 59, 60], [{"do": "rescued", "book_record": "swap", "consents": agreed_swap, "proof": rescue_proof(swap, s_done, standby=RESERVE[1:5], planned=True), "entries": ["s3"], "working": by_light["working"], "expect": now(4)}], member=B, **in_roomy)
    old("rescue-left-out-what-this-member-knows-to-be-covered", [24], [returns("rescue-2", G_LINE[:2], CONFLICT)], member=D)
    old("rescue-without-enough-standby-members", [14, 61], [returns("rescue-3", G_LINE, NOT_YOU) | {"proof": rescue_proof(b3, G_LINE, standby=RESERVE[:2])}], member=D)
    # A standby member
    asked = RESERVE[3]
    note = lambda number=None, record=None, locked=None: {"rescue_round": None if number is None else str(number), "rescue_seen": record and digest(full(record)), "rescue_locked": locked and {"round": str(locked[0]), "book_record": digest(full(locked[1]))}}

    def propose(record, line, expect, number=ROUND, when=BEGINS, noted=None, person=True, old=(A, C), **k):
        record_ = full(record)
        expect = {**expect, **({"note": noted} if noted else {})}
        return {"do": "propose", "book_record": record, "round": str(number), "proposer": RESERVE[number % 4], "from": place(line), "at": when, "person": person, "stops": for_rescue("stop", record_, line, old), "consents": consents(record_),
                "ready": ready(record_, place(line), record_["members"]), "entries": [], **k, **({"also": "note"} if noted else {}), "expect": expect}

    def confirm(record, line, expect, number=ROUND, when=BEGINS, noted=None, who=(RESERVE[0], RESERVE[1], RESERVE[3]), **k):
        return {"do": "confirm", "book_record": record, "round": str(number), "from": place(line), "at": when, "seen": for_rescue("rescue-seen", full(record), line, who, number), **k, **({"also": "note"} if noted else {}), "expect": {**expect, **({"note": noted} if noted else {})}}

    def standby(what, rules, steps, note=None, **k):
        cases.append(story(what, rules, steps, note, **{**dict(standby_member=asked, book="book", holds=["g0", "g1", "g2"], covered=at(11, 1)), **k}))
    READY, LOCKS, nothing = {"statement": "rescue-seen"}, {"statement": "rescue"}, note()
    first, agreed = propose("rescue-3", G_LINE, READY, noted=note(ROUND, b3)), confirm("rescue-3", G_LINE, LOCKS, noted=note(ROUND, b3, (ROUND, b3)))
    standby("standby-member-agrees-in-two-steps", [11, 61], [first, agreed], "Its copy ends with the same covered checkpoint as the rescue, and that is no reason to refuse.")
    standby("nobody-has-confirmed-at-the-standby-member", [60, 61], [propose("rescue-3", G_LINE, NOBODY, noted=nothing, person=False), first])
    standby("round-that-has-not-begun", [61], [propose("rescue-3", G_LINE, NOT_NOW, when=at(11, 59, 59, day=4), noted=nothing), propose("rescue-3", G_LINE, NOT_NOW, number=ROUND + 4000000, noted=nothing), first], "The refusal changes nothing in the note, so the same message counts when the round has begun.")
    later = lambda minutes, seconds=0: at(12, minutes, seconds, day=4)
    standby("confirmation-follows-just-one-record", [60, 61], [
        first, propose(second, G_LINE, NOBODY, number=ROUND + 1, when=later(10), person=False),
        propose("rescue-3", G_LINE, READY, number=ROUND + 1, when=later(10), person=False),
        confirm("rescue-3", G_LINE, LOCKS, number=ROUND + 1, when=later(10),
                seen=for_rescue("rescue-seen", b3, G_LINE, (RESERVE[0], RESERVE[1], asked), ROUND + 1, later(10)))],
        "A person already confirmed this record before the first statement left. Another record still needs its own confirmation.")
    standby("round-before-the-present-one", [61], [propose("rescue-3", G_LINE, READY, when=later(20, 30)), confirm("rescue-3", G_LINE, LOCKS, when=later(31))], "Two rounds have begun since. No higher one was heard of, so this one counts.")
    standby("rounds-that-were-skipped-and-come-late", [61], [propose("rescue-3", G_LINE, READY, number=ROUND + 2, when=later(20)), propose("rescue-3", G_LINE, {**ENDED, "round": str(ROUND + 2)}, number=ROUND + 1, when=later(21), noted=note(ROUND + 2, b3)),
                                                              propose(second, G_LINE, {**ENDED, "round": str(ROUND + 2)}, number=ROUND + 2, when=later(21)), confirm("rescue-3", G_LINE, {**ENDED, "round": str(ROUND + 2)}, number=ROUND, when=later(22))],
            "The first two standby members are gone, so their rounds passed without a proposal.")
    standby("another-standby-member-proposes", [61], [{**propose("rescue-3", G_LINE, NOT_YOU), "proposer": RESERVE[1]}])
    standby("no-standby-member-of-this-term", [61], [propose("rescue-3", G_LINE, NOT_YOU)], standby_member=RESERVE[5])
    refuses = {**NOT_NOW, "sends": {"record": b3, "cosigns": for_rescue("rescue-seen", b3, G_LINE, (RESERVE[0], RESERVE[1], RESERVE[3]), ROUND)}}
    in_457 = lambda number=ROUND + 1: for_rescue("rescue-seen", second, G_LINE, RESERVE[:3], number)
    standby("quorum-in-the-proposed-round-opens-the-lock", [61], [
        first, agreed, propose(second, G_LINE, READY, number=ROUND + 1, when=later(10),
                               seen=for_rescue("rescue-seen", second, G_LINE, RESERVE[:3], ROUND + 1, later(10)))],
        "The other three gave rescue-seen in a round higher than the lock. They need not wait another round.")
    others = for_rescue("rescue-seen", b3, G_LINE, RESERVE[:3], ROUND)
    own = for_rescue("rescue-seen", b3, G_LINE, [asked], ROUND)[0]
    standby("own-statement-from-an-earlier-round", [9, 61], [
        first, confirm("rescue-3", G_LINE, MISSING, seen=others + [{**own, "epoch": str(ROUND - 1)}], noted=note(ROUND, b3)), agreed],
        "Three others in this round do not replace this member's own statement for it.")
    standby("own-statement-no-longer-counts", [9, 61], [
        first, confirm("rescue-3", G_LINE, MISSING, seen=others + [own], not_accepted=[digest(own)], noted=note(ROUND, b3))],
        "The member itself must be among those that count for the round.")
    standby("rescue-for-another-history", [9, 61], [
        first, confirm("rescue-3", G_LINE[:2], WRONG, noted=note(ROUND, b3)), agreed],
        "The statements are all for two entries. This member checked three.")
    standby("locked-record-comes-first", [61], [first, agreed, propose(second, G_LINE, refuses, number=ROUND + 1, when=later(10), noted=note(ROUND, b3, (ROUND, b3))), propose("rescue-3", G_LINE, READY, number=ROUND + 2, when=later(20)), confirm("rescue-3", G_LINE, LOCKS, number=ROUND + 2, when=later(20))],
            "The answer has the locked record with the statements that locked it, so the next one can propose it again.")
    standby("later-round-opens-the-lock", [61], [first, agreed, propose(second, G_LINE, refuses, number=ROUND + 2, when=later(20), seen=in_457(ROUND)), propose(second, G_LINE, refuses, number=ROUND + 2, when=later(20), seen=in_457()[:2]), propose(second, G_LINE, READY, number=ROUND + 2, when=later(20), seen=in_457())],
            "Enough others gave rescue-seen for the second record in the round after the lock.")
    def part(seen, expect=MISSING, **k):
        return confirm("rescue-3", G_LINE, expect, seen=seen, **k)

    standby("statements-of-another-round-or-too-few", [61], [
        first, part(others[:2]), part(others),
        part(for_rescue("rescue-seen", b3, G_LINE, (RESERVE[0], RESERVE[1], asked), ROUND - 4)), agreed])
    partial = part([others[0], own], noted=note(ROUND, b3))
    locked = note(ROUND, b3, (ROUND, b3))
    standby("own-vote-in-the-first-copy", [36, 61], [
        first, partial, part(others, LOCKS, noted=locked)],
        "One member occurs twice. This member's own vote was in the first copy.")
    standby("own-vote-in-the-last-copy", [36, 61], [
        first, part(others), part([own], LOCKS, noted=locked)],
        "Three other members have voted. This member still needs its own statement.")
    standby("a-repeat-is-still-one-vote", [36, 61], [
        first, partial, first, partial, part([others[1]], LOCKS, noted=locked)],
        "A repeated proposal for the same round keeps the votes, each counted once.")
    standby("saved-vote-no-longer-counts", [9, 36, 61], [
        first, partial, part(others[1:], not_accepted=[digest(own)], noted=note(ROUND, b3))],
        "When the others arrive, this member's earlier vote no longer counts.")
    standby("new-round-needs-its-own-votes", [36, 61], [
        first, part(others),
        propose("rescue-3", G_LINE, READY, number=ROUND + 1, when=later(10), person=False),
        part(for_rescue("rescue-seen", b3, G_LINE, [asked], ROUND + 1, later(10)),
             number=ROUND + 1, when=later(10), noted=note(ROUND + 1, b3))],
        "The record has not changed. The votes from the earlier round do not carry over.")
    standby("confirms-only-what-it-has-seen", [61], [confirm("rescue-3", G_LINE, MISSING, noted=nothing)])
    standby("too-early-for-a-standby-member", [61], [propose({**b3, "issued_at": at(10, 55, day=4)}, G_LINE, NOT_NOW, number=ROUND - 6, when=at(11, 0, 59, day=4)), propose({**b3, "issued_at": at(10, 55, day=4)}, G_LINE, READY, number=ROUND - 6, when=at(11, 1, day=4))])
    standby("standby-member-knows-a-longer-covered-history", [60, 61], [propose("rescue-2", G_LINE[:2], behind(entries=G_LINE), noted=nothing)])
    standby("statement-of-an-old-member-is-missing", [61], [propose("rescue-3", G_LINE, MISSING, old=(A,)), first])
    def pieces(expect, **k):
        return propose("rescue-3", G_LINE, expect, **{"stops": [], "ready": [], "consents": [], **k})

    left, right = first["stops"]
    accepted, prepared = first["consents"], first["ready"]
    standby("proposal-in-three-copies", [36, 61], [
        pieces(MISSING, ready=prepared, stops=[left], person=False, noted=nothing),
        pieces(MISSING, consents=accepted, stops=[left], noted=nothing),
        pieces(READY, stops=[right], noted=note(ROUND, b3)), agreed],
        "A repeated stop does not replace the missing member. All statements are present on the third copy.")
    standby("consent-ended-before-the-last-stop", [9, 36, 61], [
        pieces(MISSING, consents=accepted, ready=prepared),
        pieces(MISSING, stops=[left, right], not_accepted=[digest(accepted[0])], noted=nothing)],
        "The first consent no longer counts when both old members have stopped.")
    standby("approval-withdrawn-before-the-last-copy", [36, 60, 61], [
        pieces(MISSING, stops=[left, right], ready=prepared),
        pieces(NOBODY, consents=accepted, person=False, noted=nothing),
        pieces(READY, noted=note(ROUND, b3))],
        "The member has every statement. It still needs the person's confirmation before its first vote.")
    standby("two-proposals-come-in-parts", [36, 61], [
        pieces(MISSING, ready=prepared),
        propose(second, G_LINE, MISSING, ready=[]),
        pieces(READY, stops=[left, right], consents=accepted)],
        "Both records name the same history. The earlier ready statements count only for the first record.")
    standby("a-bad-copy-does-not-replace-the-good-one", [36, 61], [
        pieces(MISSING, consents=accepted, ready=prepared),
        pieces(WRONG, stops=for_rescue("stop", b3, G_LINE, (A, D)), noted=nothing),
        pieces(READY, stops=[left, right])])
    standby("a-later-quorum-in-two-copies", [36, 61], [
        first, agreed,
        propose(second, G_LINE, refuses, number=ROUND + 2, when=later(20), seen=in_457()[:2], ready=[]),
        propose(second, G_LINE, READY, number=ROUND + 2, when=later(20), seen=in_457()[2:], stops=[], consents=[])],
        "The three statements for the second record are from one round higher than the lock.")
    standby("statement-of-another-old-member", [61], [propose("rescue-3", G_LINE, WRONG, old=(A, C, D))], "The record names a and c only.")
    standby("statement-of-a-stranger", [61], [propose("rescue-3", G_LINE, NOT_YOU, old=(A, C, STRANGER))])
    standby("statements-about-another-record", [60, 61], [propose(second, G_LINE, WRONG, stops=for_rescue("stop", b3, G_LINE, (A, C)))])
    standby("working-key-for-stop", [9, 61], [propose("rescue-3", G_LINE, NOT_YOU, working=[digest(for_rescue("stop", b3, G_LINE, (C,))[0])])])
    standby("working-key-for-a-consent", [59, 61], [propose("rescue-3", G_LINE, NOT_YOU, working=[digest(consents(b3)[0])])], "Only a light replacement goes with working keys.")
    standby("consent-to-a-rescue-is-missing", [1, 61], [propose("rescue-3", G_LINE, MISSING, consents=consents(b3)[1:])])
    standby("new-member-of-a-rescue-is-not-ready", [61], [propose("rescue-3", G_LINE, MISSING, ready=ready(b3, place(G_LINE), b3["members"][1:]))])
    standby("too-few-have-checked-everything", [61], [propose("rescue-3", G_LINE, NOT_YOU, ready=ready(b3, place(G_LINE), b3["members"][:2]) + ready(b3, place(G_LINE), b3["members"][2:], "0", "2"))])
    standby("entries-of-the-history-are-missing", [61], [propose(longer, G_LINE, MISSING), propose(longer, G_LINE, READY, entries=["g2"])], **only_two)
    standby("the-history-arrives-last", [36, 61], [
        propose(longer, G_LINE, MISSING),
        propose(longer, G_LINE, READY, entries=["g2"], stops=[], consents=[], ready=[])],
        "The missing entry completes the proposal. No statement is sent twice.", **only_two)
    standby("standby-member-completes-the-planned-change", [60, 61], [propose("planned", G_LINE + [end], READY, entries=["end"], next_book="planned", ready=wanted["ready"]), confirm("planned", G_LINE + [end], LOCKS)])
    begins_at = (ROUND - 6, at(11, 0, 59, day=4), at(11, 1, day=4))
    in_plan = dict(entries=["end"], next_book="planned", ready=wanted["ready"])
    standby("too-early-for-the-planned-change", [60, 61], [propose("planned", G_LINE + [end], NOT_NOW, number=begins_at[0], when=begins_at[1], **in_plan), propose("planned", G_LINE + [end], READY, number=begins_at[0], when=begins_at[2], **in_plan)],
            "The record has no last_covered. The time runs from the newest covered checkpoint that this standby member knows, of 11:01 on the first day.")
    first_ones = dict(entries=["g0", "g1", "g2", "end"], next_book="planned", ready=wanted["ready"])
    standby("planned-change-and-nothing-was-ever-covered", [60, 61], [propose("planned", G_LINE + [end], NOT_NOW, number=ROUND - 25, when=at(7, 59, 59, day=4), **first_ones), propose("planned", G_LINE + [end], READY, number=ROUND - 24, when=at(8, day=4), **first_ones)],
            "Then it runs from issued_at of the halted book record.", holds=[], covered=None)
    def planned_part(entries, expect):
        return propose("planned", G_LINE + [end], expect, entries=entries, stops=[], consents=[], ready=[])

    standby("the-membership-entry-arrives-first", [36, 61], [
        propose("planned", G_LINE + [end], MISSING, **in_plan),
        planned_part(["g2", "g0"], MISSING), planned_part(["g2"], MISSING),
        planned_part(["g1"], READY)],
        "Keep the entry at each position under this root. A repeat cannot fill the gap at position one.",
        holds=[], covered=None)
    standby("ready-was-for-the-wrong-prefix", [20, 36, 61], [
        propose("planned", G_LINE + [end], WRONG, entries=["end"], next_book="planned",
                ready=ready(full("planned"), place(G_LINE + [end]), full("planned")["members"])),
        propose("planned", G_LINE + [end], READY, **in_plan)],
        "Ready is for the history before the change. A later copy gives the correct prefix.")
    of_seven_places = lambda expect, **k: {**propose("swap", s_done, expect, entries=["s3"], old=(A, C), **{**by_light, **k}), "proposer": RESERVE[ROUND % 7]}
    short = by_light["ready"][:2]
    standby("standby-member-completes-the-light-replacement", [59, 60, 61], [
        of_seven_places(MISSING, consents=agreed_swap[1:], ready=short),
        of_seven_places(MISSING, ready=short), of_seven_places(READY),
        confirm("swap", s_done, LOCKS, who=RESERVE[:4])],
        "The promoted member is ready, and b, which stays, needs no new statement.", **in_roomy)
    standby("replacement-complete-on-second-copy", [36, 59, 60, 61], [
        of_seven_places(MISSING, consents=agreed_swap[1:]), of_seven_places(READY, ready=short)],
        "The promoted member gave ready in the first copy. The remaining consent follows.", **in_roomy)
    standby("too-few-old-members-for-the-planned-change", [60, 61], [propose("planned", G_LINE + [end], NOT_YOU, entries=["end"], next_book="planned", ready=wanted["ready"], old=(A,))])
    standby("rescue-is-already-valid", [61], [returns("rescue-3", G_LINE, now(3)), propose("rescue-3", G_LINE, ENDED)])
    # The first entry of a term that began by rescue
    entered = lambda since: {**G_NEXT, "since": since, "names": by_name(*([called("pause")] if since else []), called(CASH))}
    begins = lambda item, expect, line=G_LINE, rows=R_NEXT: look(head(line + [item], rows, at(12, 11, day=4), term=1, book=GB), at(12, 11, day=4), [item], expect)
    new_term = dict(member=C, book="rescue-3", halted="book")
    old("first-entry-after-a-rescue", [19, 22, 61], [look(head(G_LINE, R2_AT_NOON, at(12, 11, day=4), term=1, book=GB), at(12, 11, day=4), [], NOT_NOW), begins(entered(None), WRONG), begins(entered(at(11, 50, day=4)), WRONG), begins(G_NEXT, SEEN)],
        "It states the pause since the newest covered checkpoint of the halted term, 3 days and 69 minutes.", **new_term)
    paid = lambda since: {**G0, "recorded_at": at(12, 10, day=4), "since": since, "names": by_name(*([called("pause")] if since else []), called(BANK))}
    old("first-entry-after-a-rescue-of-a-book-that-covered-nothing", [19, 61], [begins(paid(None), WRONG, [], R0), begins(paid(at(8)), SEEN, [], R0 + [name_row("pause", 0)])], "The pause runs from issued_at of the halted book record.", **{**new_term, "book": rescued([], None), "holds": [], "covered": None})
    # A completed change of members: its entry ended the term
    after_change = lambda since, expect: look(head(G_LINE + [end, {**entered(since), "position": "4"}], [balance(BUYER, "free", 3800), balance(MAKER, "free", 1150), balance(FRIEND, "free", 100), balance("own", "free", -5050), name_row(BANK, 0), name_row(CASH, 4), name_row("pause", 4), SPENT_ROW], at(12, 11, day=4), term=1, book=GB),
                                              at(12, 11, day=4), [{**entered(since), "position": "4"}], expect)
    completed = dict(member=C, book="planned", halted="book", holds=["g0", "g1", "g2", "end"])
    old("first-entry-after-a-rescue-that-completed-a-change", [19, 60], [after_change(at(11, 1), WRONG), after_change(at(12), SEEN)], "The pause runs from recorded_at of the entry that ended the term.", **completed)
    old("first-entry-after-a-completed-change-and-nothing-was-ever-covered", [19, 60], [after_change(None, WRONG), after_change(at(8), WRONG), after_change(at(12), SEEN)], **{**completed, "covered": None})
    # A sign of life (LDG-059)
    alive = dict(holds=["g0", "g1", "g2"], covered=None)
    old("sign-of-life", [10, 59], [look("c3", at(11, 50), [], NOT_NOW), cover("c3", now(3)), look("c2", at(11, 50), [], NOT_NOW), look("c3", at(11, 50), [], SEEN)], "The member may confirm the checkpoint of 11:01 late, but only when it knows that it is the newest covered one.", **alive)
    old("sign-of-life-after-replace-seconds", [10, 59], [cover("c3", now(3)), look("c3", at(11, 1, 1, day=8), [], NOT_NOW), look("c3", at(11, 1, day=8), [], SEEN)], "replace_seconds is 604,800.", **alive)
    write("rescues", "How a book with standby members goes on when more members are lost than it can do without. member is an old member of the halted term, and standby_member one of its standby members. holds are the entries that it has, up to the covered checkpoint of the instant covered. "
          "Quorum is 3 of 4 members and 3 of 4 standby members, silent_seconds is 600 and rescue_seconds 259,200. note is what the standby member has written elsewhere after the step. halted is the book record of the term before. All signatures are good, and working lists the digests of records that only a working key signed.", cases, records)


def replacements():
    term = book_record(standby=RESERVE, standby_quorum=4, replace_seconds=604800, rescue_seconds=259200, nonce="spare")
    new = book_record(**{**BY_HAND, **dict(book=digest(term), previous=digest(term), standby=RESERVE[1:], standby_quorum=4, members=sorted([A, B, C, RESERVE[0]]), enter_by=at(12, day=9), nonce="spare-2", issued_at=at(8, day=9))})
    cases, day = [], lambda n, hour=8, minute=0, second=0: at(hour, minute, second, day=n)

    def add(what, promotes, warns, heard, when, note=None, ready=RESERVE, record="spare", **k):
        cases.append(case(what, [59], {"promotes": promotes, "warns": warns}, note, term=record, heard=heard, at=when, ready=list(ready), **k))
    add("heard-within-a-day", None, False, [day(1), day(2)], day(2, 23, 59, 59))
    add("silent-for-a-day-and-nearly-a-pulse", None, False, [day(1), day(2)], day(3, 8, 59, 59), "In a quiet book the next covered checkpoint can come an hour after the last one.")
    add("silent-for-a-day", None, True, [day(1), day(2)], day(3, 9), "One day and one pulse. The operators have nearly six more days.")
    add("quiet-book-with-the-longest-pulse", None, False, [day(1), day(2)], day(3, 8, 5), "pulse_seconds is 86,400, and the member waits for the next checkpoint.", record="quiet")
    add("silent-in-a-quiet-book", None, True, [day(1), day(2)], day(4), record="quiet")
    add("nearly-due-with-the-longest-pulse", None, False, [day(1), day(2)], day(3, 8, 35), "replace_seconds is 88,501, less than a third of it and a pulse.", record="hasty")
    add("due-with-the-longest-pulse", RESERVE[0], True, [day(1), day(2)], day(3, 8, 35, 1), "The warning comes at latest now.", record="hasty")
    due = lambda what, who, expect, note=None: cases.append(case(what, [59], {"may_be_replaced": sorted(expect)}, note, term="spare", due=sorted(who)))
    due("first-writer-goes-first", [A, C], [A], "It signs every record of a light replacement, so nobody else can go before it.")
    due("two-others-are-due", [C, D], [C, D])
    add("silent-for-less-than-replace-seconds", None, True, [day(1), day(2)], day(9, 7, 59, 59))
    add("silent-for-replace-seconds", RESERVE[0], True, [day(1), day(2)], day(9))
    add("a-newer-turn-arrived-first", None, True, [day(3), day(1), day(2)], day(9), "Count from the latest qualifying instant even when evidence arrived out of order. Six days are too few.")
    add("first-standby-member-is-not-ready", RESERVE[1], True, [day(1), day(2)], day(9), "The order of the answers does not count, only the order in the list.", ready=[RESERVE[2], RESERVE[1]])
    add("no-standby-member-is-ready", None, True, [day(1), day(2)], day(9), ready=[])
    add("never-made-a-statement", RESERVE[0], True, [day(1)], day(8), "The time runs from the book record that brought it into members.")
    add("forked-member", RESERVE[0], False, [day(1), day(2)], day(2, 9), forked=True)
    add("no-standby-member-can-be-spared", None, True, [day(1), day(2)], day(9), "With four standby members a promotion would leave three. The operators have to add one.", record="guarded")
    after = "spare-2"
    add("the-one-promoted-last-has-said-nothing", None, True, [day(1), day(2)], day(9, 9), "One member was replaced an hour ago. The next one has to wait.", record=after, promoted=False, ready=RESERVE[1:])
    add("the-one-promoted-last-has-confirmed", RESERVE[1], True, [day(1), day(2)], day(9, 9), "The silence of the second member did not begin again with the new term.", record=after, promoted=True, ready=RESERVE[1:])
    add("a-second-member-silent-one-second-before-the-wait-ends", None, True, [day(1), day(2)], day(16, 7, 59, 59), "Another member has been silent for longer than a week. The member promoted last still has one second to confirm.", record=after, promoted=False, ready=RESERVE[1:])
    add("the-one-promoted-last-is-silent-too", RESERVE[1], True, [day(9)], day(16), "Its own silence counts from the book record that brought it in, and the wait ends at the same instant.", record=after, promoted=False, ready=RESERVE[1:])

    def agree(what, expect, note=None, change=None, heard=(day(1), day(2)), when=day(9), asked=day(9, 7, 50), answered=False, **k):
        cases.append(case(what, [59], expect, note, term="spare", new={**new, **(change or {})}, heard=list(heard), at=when, asked=asked, answered=answered, **k))
    YES_, second = {"agrees": True}, sorted([A, B, *RESERVE[:2]])
    agree("present-member-agrees", YES_)
    agree("present-member-heard-it-yesterday", NOT_YOU, "The writer left the statements of this member out. It sent them to the others itself.", heard=[day(1), day(8)])
    agree("a-turn-before-consent", NOT_YOU, "A new turn counts even after the full wait for a reply.", heard=[day(1), day(2), day(9, 7, 59)])
    agree("member-answers", NOT_YOU, answered=True)
    agree("member-was-not-asked", NOT_YOU, asked=None)
    agree("member-can-still-answer", NOT_YOU, "silent_seconds is 600.", asked=day(9, 7, 50, 1))
    agree("forked-member-is-not-asked", YES_, heard=[day(1), day(9)], asked=None, forked=True)
    agree("next-one-has-to-wait", NOT_YOU, promoted=False, heard=[day(1)], when=day(7), asked=day(7, 7))
    agree("two-members-at-once", NOT_YOU, change={"members": second, "standby": RESERVE[2:]})
    write("replacements", "Early replacement of one member. heard has the instants that count for this member: of the newest covered checkpoint and turn for which it made a statement, and of the book record that brought it into members. promotes is the standby member that the writer proposes, and warns says whether software warns the operators. "
          "ready has the standby members that are ready for the change. promoted says whether the member promoted last has confirmed a covered checkpoint of this term. due has the members that are due at the same time, and may_be_replaced those that the writer may replace first. Where new is given, a present member decides whether it agrees with a working key. asked is when it sent the newest covered checkpoint to the member that goes, and answered whether this member replied.",
          cases, {"spare": term, "guarded": GUARDED, "spare-2": new, "quiet": {**term, "pulse_seconds": 86400}, "hasty": {**term, "pulse_seconds": 86400, "replace_seconds": 88501}})


def competitions():
    """A payment and a change of members at position 1."""
    new, end = next_term(DAY[:1], at(9, 30), issued_at=at(9, 10))
    history, pay = {"size": "1", "root": root(DAY_NAMES[:1])}, {**E1, "recorded_at": at(9, 30)}
    c1, with_pay, with_end = head(DAY[:1], R0, at(9, 1)), head([E0, pay], R1, at(9, 31)), head([E0, end], R0, at(9, 31))
    records = {"book": FIRST, "e0": E0, "payment": pay, "change": end, "next-book": new, "c1": c1, "with-payment": with_pay, "with-change": with_end, **PAPERS}
    change = {"next_book": "next-book", "consents": consents(new), "ready": ready(new, history, new["members"])}

    def look(c, entries, expect, when=at(9, 31), **k):
        return {"do": "checkpoint", "checkpoint": c, "at": when, "entries": entries, **k, "expect": expect}

    def show(c):
        return {"do": "show", "checkpoint": c, "cosigns": all_say((A, B, C), "seen", records[c]), "expect": YES}

    def ask(entries, start, expect, **k):
        return {"do": "ask-turn", "turn": turn(start, at(10, 15), covered=at(9, 1)), "at": at(10, 15), "entries": entries, "passed": None, "contradiction": None, "signed_by": [B], **{"proof": [], **k}, "expect": expect}
    begin = [look("c1", ["e0"], SEEN, at(9, 1)), show("c1"), {"do": "cover", "checkpoint": "c1", "cosigns": all_say((A, B, C), "checkpoint", c1), "expect": {"confirmed": "1"}}]
    cases = []

    def add(what, steps, note=None, rules=(20, 21)):
        cases.append(story(what, rules, begin + steps, note, member=C, book="book"))
    paid, changed = [look("with-payment", ["payment"], SEEN)], [look("with-change", ["change"], SEEN, **change)]
    add("payment-first", paid + [show("with-payment"), look("with-change", ["change"], CONFLICT, **change)], "The change of members needs a new position.")
    add("change-first", changed + [show("with-change"), look("with-payment", ["payment"], CONFLICT)], "The payment is entered in the next term.")
    add("older-checkpoint-after-the-change", [look(head([E0], R0, at(9, 30)), [], SEEN, at(9, 30))] + changed + [show("with-change"), {"do": "cover", "checkpoint": "with-change", "cosigns": all_say((A, B, C), "checkpoint", with_end), "expect": {"confirmed": "2"}},
        {**show("c1"), "checkpoint": head([E0], R0, at(9, 30)), "cosigns": all_say((A, B, C), "seen", head([E0], R0, at(9, 30))), "expect": NOT_NOW}], "The change of members is covered. An answer that arrives late must not cover an older checkpoint of the ended term.", (21, 40))
    late = {**E1, "position": "2", "recorded_at": at(9, 32)}
    add("older-checkpoint-while-the-end-is-missing", [look(head([E0], R0, at(9, 30)), [], SEEN, at(9, 30)), {"do": "cover", "checkpoint": "with-change", "cosigns": all_say((A, B, D), "checkpoint", with_end), "expect": {"confirmed": "1"}},
        {**show("c1"), "checkpoint": head([E0], R0, at(9, 30)), "cosigns": all_say((A, B, C), "seen", head([E0], R0, at(9, 30))), "expect": NOT_NOW}], "The member knows that a longer history is covered and holds none of its new entries. One of them could end the term.", (21, 40))
    earlier, over = head([E0], R0, at(9, 30)), {"do": "cover", "checkpoint": "with-change", "cosigns": all_say((A, B, D), "checkpoint", with_end), "expect": {"confirmed": "1"}}
    shown_early = {**show("c1"), "checkpoint": earlier, "cosigns": all_say((A, B, C), "seen", earlier)}
    add("older-statements-again-after-the-change", [look(earlier, [], SEEN, at(9, 30)), shown_early] + changed + [show("with-change"), {**over, "cosigns": all_say((A, B, C), "checkpoint", with_end), "expect": {"confirmed": "2"}},
        look(earlier, [], NOT_NOW, at(9, 40)), {**shown_early, "expect": NOT_NOW}, look("with-change", [], SEEN, at(9, 40)), show("with-change")],
        "Member c made both statements for the older checkpoint before the change. It does not repeat them, because a certificate with them would hide the end of the term. What it said about the end, it says again.", (21, 36))
    add("older-turn-again-after-the-change", [ask([], [E0], TURN), ask([], [E0], TURN), over, ask([], [E0], ENDED)], "The start of this turn is shorter than the history that ended the term.", (21, 36))
    add("payment-after-the-change", changed + [look(head([E0, end, late], R1, at(9, 33)), [late], ENDED, at(9, 33))])
    add("change-without-its-papers", [look("with-change", ["change"], MISSING)])
    sent_payment = behind(c1, confirmed=with_pay, covering=(A, B, C), seeing=(A, B, C), entries=[pay],
                          papers={digest(ORDER): ORDER})
    sent_change = behind(c1, confirmed=with_end, covering=(A, B, C), seeing=(A, B, C), entries=[end],
                         papers={digest(new): new, "consents": change["consents"], "ready": change["ready"]})
    add("successor-leaves-out-the-payment", paid + [show("with-payment"), ask(["change"], [E0, end], sent_payment, **change), ask([], [E0, pay], TURN)], "A confirmed payment survives the loss of the writer.", (16, 20))
    in_new_term, at_two = head([E0, end], R0, at(9, 32), term=1), [{**r, "position": "2"} if r["row"] == "name" and r["position"] == "1" else r for r in R1]
    cases.append(story("payment-after-the-change-in-the-new-term", [20, 21], [look(in_new_term, [], SEEN, at(9, 32)), look(head([E0, end, late], at_two, at(9, 33), term=1), [late], SEEN, at(9, 33))],
                       "The new member holds the history with the change of members, and its covered checkpoint is from 09:31.", member=NEW, book="next-book", holds=["e0", "change"], covered=at(9, 31)))
    slower, in_time = {**late, "recorded_at": at(10, 14)}, {**late, "recorded_at": at(10, 16)}
    cases.append(story("first-entry-of-the-next-term-with-a-slow-clock", [10, 19, 21], [look(head([E0, end, slower], at_two, at(10, 14), term=1), [slower], NOT_NOW, at(10, 14)), look(head([E0, end, in_time], at_two, at(10, 16), term=1), [in_time], SEEN, at(10, 16))],
                       "The checkpoint that ended term 0 is from 10:16. No entry of term 1 is earlier, although the pause counts from 09:30.", member=NEW, book="next-book", holds=["e0", "change"], covered=at(10, 16)))
    states_it = entry(2, "post", at(10, 40), since=at(9, 30), names=[called("pause")])
    cases.append(story("pause-around-the-end-of-a-term", [19, 21], [look(head([E0, end], R0, at(10, 40), term=1), [], NOT_NOW, at(10, 40)), look(head([E0, end, states_it], R0 + [name_row("pause", 2)], at(10, 40), term=1), [states_it], SEEN, at(10, 40))],
                       "A successor brought the end of the term to a quorum at 10:16, but the last entry is from 09:30. The time counts from there.", member=NEW, book="next-book", holds=["e0", "change"], covered=at(10, 16)))
    finish = turn([E0, end], at(10, 15), covered=at(9, 1))
    add("successor-completes-the-change", changed + [show("with-change"), ask(["payment"], [E0, pay], sent_change), ask([], [E0, end], TURN),
                                                     {"do": "turned", "turn": finish, "cosigns": all_say((B, C, D), "turn", finish), "entries": [], "expect": {"confirmed": "2"}},
                                                     look(head([E0, end], R0, at(10, 16), 1, B), [], SEEN, at(10, 16))], "The new writer adds nothing and brings the same end of the term to a quorum.", (17, 21))
    add("payment-that-was-only-seen", paid + [ask(["change"], [E0, end], TURN, proof=all_say((A, D), "seen", with_end), **change)], "Nobody had confirmed the payment, so it was not covered. The parties send it again in the next term.", (16, 40))
    add("end-of-a-term-comes-late", [look(head([E0, end], R0, at(11)), ["change"], SEEN, at(11), **change)],
        "Only a checkpoint that ends its term may lie more than pulse_seconds + 300 seconds after the covered one.", (19, 21))
    at_noon_pause = lambda since: entry(2, "post", at(12, 6), since=since, names=[called("pause")])
    cases.append(story("empty-checkpoint-in-the-next-term-is-late", [19, 21], [
        look(head([E0, end], R0, at(12, 6), term=1), [], NOT_NOW, at(12, 6)),
        look(head([E0, end, at_noon_pause(at(11))], R0 + [name_row("pause", 2)], at(12, 6), term=1), [at_noon_pause(at(11))], WRONG, at(12, 6)),
        look(head([E0, end, at_noon_pause(at(9, 30))], R0 + [name_row("pause", 2)], at(12, 6), term=1), [at_noon_pause(at(9, 30))], SEEN, at(12, 6))],
        "The empty checkpoint of term 1 does not end its term, and the pause counts from recorded_at of the entry members.", member=NEW, book="next-book", holds=["e0", "change"], covered=at(11)))
    quiet_covers = [{"do": "cover", "checkpoint": head([E0, end], R0, at(9 + (32 + i) // 60, (32 + i) % 60), term=1),
                     "cosigns": all_say((A, B, C), "checkpoint", head([E0, end], R0, at(9 + (32 + i) // 60, (32 + i) % 60), term=1)), "expect": {"confirmed": "2"}} for i in range(60)]
    quiet_bad, quiet_ok = entry(2, "post", at(10, 32), since=at(9, 30), names=[called("pause")]), entry(2, "post", at(10, 32))
    cases.append(story("quiet-new-term", [19, 21], quiet_covers + [
        look(head([E0, end, quiet_bad], R0 + [name_row("pause", 2)], at(10, 32), term=1), [quiet_bad], WRONG, at(10, 32)),
        look(head([E0, end, quiet_ok], R0, at(10, 32), term=1), [quiet_ok], SEEN, at(10, 32))],
        "60 empty covered checkpoints in term 1 move c forward, even though the last entry still has kind members.", member=NEW, book="next-book", holds=["e0", "change"], covered=at(9, 31)))
    second_end = head([E0, end], R0, at(9, 45))
    t1_new = {**turn([E0, end], at(10, 56), covered=at(9, 45)), "term": "1"}
    turn_wrong = entry(2, "turn", at(10, 56), records=[digest(t1_new)], since=at(9, 45), names=[called("pause")])
    turn_right = entry(2, "turn", at(10, 56), records=[digest(t1_new)], since=at(9, 30), names=[called("pause")])
    cases.append(story("end-of-a-term-covered-twice", [16, 19, 21], [
        {"do": "cover", "checkpoint": second_end, "cosigns": all_say((A, B, C), "checkpoint", second_end), "old": "book", "expect": {"confirmed": "2"}},
        {"do": "ask-turn", "turn": t1_new, "at": at(10, 56), "entries": [], "passed": None, "contradiction": None, "signed_by": [B], "proof": [], "expect": TURN},
        {"do": "turned", "turn": t1_new, "cosigns": all_say((A, B, C), "turn", t1_new), "entries": [], "expect": {"confirmed": "2"}},
        look(head([E0, end, turn_wrong], R0 + [name_row("pause", 2)], at(10, 56), 1, B, 1), [turn_wrong], WRONG, at(10, 56)),
        look(head([E0, end, turn_right], R0 + [name_row("pause", 2)], at(10, 56), 1, B, 1), [turn_right], SEEN, at(10, 56))],
        "A second covered checkpoint of term 0 still ends term 0, so a turn in term 1 with its issued_at in last_covered counts from recorded_at of the entry members.",
        member=NEW, book="next-book", holds=["e0", "change"], covered=at(9, 31)))
    eight_h = entry(2, "post", at(17, 31), since=at(9, 30), names=[called("pause")])
    after_change = head([E0, end, eight_h], R0 + [name_row("pause", 2)], at(17, 31), term=1)
    ask_early = {**turn([E0, end, eight_h], at(17, 35), covered=at(17, 31)), "term": "1"}
    own_pause = entry(3, "post", at(1, 32, day=2), since=at(17, 31), names=[called("pause", "2")])
    after_own = head([E0, end, eight_h, own_pause], R0 + [name_row("pause", 3)], at(1, 32, day=2), term=1)
    ask_later = {**turn([E0, end, eight_h, own_pause], at(1, 35, day=2), covered=at(1, 32, day=2)), "term": "1"}
    cases.append(story("change-of-members-took-eight-hours", [16, 19, 21], [
        look(after_change, [eight_h], SEEN, at(17, 31)),
        {"do": "cover", "checkpoint": after_change, "cosigns": all_say((A, B, C), "checkpoint", after_change), "expect": {"confirmed": "2"}},
        {"do": "ask-turn", "turn": ask_early, "at": at(17, 35), "entries": [], "passed": None, "contradiction": None, "signed_by": [B], "proof": [], "expect": NOT_YOU},
        look(after_own, [own_pause], SEEN, at(1, 32, day=2)),
        {"do": "cover", "checkpoint": after_own, "cosigns": all_say((A, B, C), "checkpoint", after_own), "expect": {"confirmed": "2"}},
        {"do": "ask-turn", "turn": ask_later, "at": at(1, 35, day=2), "entries": [], "passed": None, "contradiction": None, "signed_by": [B], "proof": [], "expect": TURN}],
        "The 8-hour pause around the change began in term 0 and does not count against the first writer of term 1. Its own 8-hour pause in term 1 does.",
        member=NEW, book="next-book", holds=["e0", "change"], covered=at(17, 30)))
    cases += _competitions_dead_writer(records, begin, changed, pay, new, end, c1, with_end, change, look, show, ask)
    write("competitions", "A payment and a change of members compete for one position. Steps as in the group members. next_book, consents and ready come with an entry of kind members. holds are the entries with which a member begins a later term. All signatures are good.", cases, records)


def _competitions_dead_writer(records, begin, changed, pay, new, end, c1, with_end, change, look, show, ask):
    """first review, case 1b and second review, case 12, #13: member-change refusal evidence, 4/3 and 7/5 term-end takeovers, and payment before member change."""
    out = []

    def step_turn(t, when, expect, entries=(), proof=(), **k):
        return {"do": "ask-turn", "turn": t, "at": when, "entries": list(entries), "passed": None, "contradiction": None, "signed_by": [t["writer"]], "proof": list(proof), **k, "expect": expect}

    def step_turned(t, who, expect, entries=()):
        return {"do": "turned", "turn": t, "cosigns": all_say(who, "turn", t), "entries": list(entries), "expect": expect}

    def step_show(c, who, expect=YES):
        return {"do": "show", "checkpoint": c, "cosigns": all_say(who, "seen", c), "expect": expect}

    def step_cover(c, who, confirmed):
        return {"do": "cover", "checkpoint": c, "cosigns": all_say(who, "checkpoint", c), "expect": {"confirmed": str(confirmed)}}

    # first review, case 1b: refusing member sends next-book, consents and ready for an entry of kind members
    sends_change = {**NOT_NOW, "sends": {
        "covered": {"checkpoint": c1, "cosigns": all_say((A, B, C), "checkpoint", c1)},
        "turn": None,
        "confirmed": {"checkpoint": with_end, "cosigns": all_say((A, B, C), "seen", with_end)},
        "entries": [end],
        "papers": {digest(new): new, "consents": change["consents"], "ready": change["ready"]},
    }}
    out.append(story("refused-turn-sends-member-change-papers", [16, 20], begin + changed + [show("with-change"), ask([], [E0], sends_change)],
                     "Refusing a turn that omits a confirmed members entry sends the next book record, consents and ready.", member=C, book="book"))

    # second review, case 12: 4/3 and 7/5 covered-but-untold term-end plays (section 6)
    succ = name("successor writer")
    for label, group, quorum, confirmed_who, lost_who, confirming_member, seen_only_member in (
            ("4-3", sorted([A, B, C, D]), 3, None, None, None, None),
            ("7-5", sorted(name("m%d" % i) for i in range(7)), 5, None, None, None, None)):
        w0 = group[0]
        if label == "4-3":
            # w0=group[0] lost; group[1], group[2] confirmed; group[3] gave only seen
            confirmed_who = (group[0], group[1], group[2])
            lost_who = (group[0],)
            survivors = (group[1], group[2], group[3])
            confirming_member, seen_only_member = group[1], group[3]
            next_members = sorted([*group[1:], NEW])
            old_writers, next_writers = [w0, succ], next_members[:2]
        else:
            # w0=group[0] and group[4] lost; group[0..4] confirmed; group[5..6] gave only seen
            confirmed_who = tuple(group[:5])
            lost_who = (group[0], group[4])
            survivors = (group[1], group[2], group[3], group[5], group[6])
            confirming_member, seen_only_member = group[1], group[5]
            next_members = sorted([*group[1:4], *group[5:], NEW, name("new member 2")])
            old_writers, next_writers = [w0, succ, group[1]], next_members[:3]
        old_book = book_record(issuer=w0, writers=old_writers, members=group, quorum=quorum, nonce="book-end-" + label)
        bk = digest(old_book)
        bank_k = paid_in(BANK, BUYER, 5000, book=bk)
        e0_k = {**E0, "book": bk, "records": [digest(bank_k)]}
        h0_k = {"size": "1", "root": root([digest(e0_k)])}
        new_k = book_record(book=bk, previous=bk, term="1", issuer=next_members[0], writers=next_writers, members=next_members, quorum=quorum, enter_by=at(13), nonce="book-next-" + label, issued_at=at(9, 10))
        end_k = entry(1, "members", at(9, 30), bk, records=[digest(new_k)])
        cons_k = consents(new_k, sorted((set(new_k["writers"]) | set(new_k["members"]) | set(confirmed_who)) - {new_k["issuer"]}))
        ready_k = ready(new_k, h0_k, new_k["members"])
        c0_k = head([e0_k], R0, at(9, 1), writer=w0, book=bk)
        c1_k = head([e0_k, end_k], R0, at(9, 31), writer=w0, book=bk)
        t1_k = turn([e0_k], at(10, 15), 1, succ, at(9, 1), book=bk)
        t2_k = turn([e0_k, end_k], at(10, 16), 2, succ, at(9, 1), book=bk)
        c2_k = head([e0_k, end_k], R0, at(10, 17), 2, succ, book=bk)
        change_k = {"next_book": new_k, "consents": cons_k, "ready": ready_k}
        init_k = [{**look(c0_k, [e0_k], SEEN, at(9, 1)), "papers": [bank_k]}, step_show(c0_k, group), step_cover(c0_k, confirmed_who, 1)]
        sends_k = {**NOT_NOW, "sends": {
            "covered": {"checkpoint": c0_k, "cosigns": all_say(confirmed_who, "checkpoint", c0_k)},
            "turn": None,
            "confirmed": {"checkpoint": c1_k, "cosigns": all_say(confirmed_who, "seen", c1_k)},
            "entries": [end_k],
            "papers": {digest(new_k): new_k, "consents": cons_k, "ready": ready_k},
        }}
        out.append(story(f"term-end-takeover-{label}-confirming", [16, 17, 20, 21], init_k + [
            look(c1_k, [end_k], SEEN, at(9, 31), **change_k), step_show(c1_k, confirmed_who),
            step_turn(t1_k, at(10, 15), sends_k),
            step_turn(t2_k, at(10, 16), TURN),
            step_turned(t2_k, survivors, {"confirmed": "2"}),
            look(c2_k, [], SEEN, at(10, 17)), step_show(c2_k, survivors), step_cover(c2_k, survivors, 2)],
            f"Confirming survivor in {label} refuses T1 with C1 and change papers, accepts T2, and covers unchanged C2.", member=confirming_member, book=old_book))
        revoked_k = [digest(say(x, "seen", c1_k)) for x in lost_who]
        out.append(story(f"term-end-takeover-{label}-seen-only", [9, 16, 17, 20, 21], init_k + [
            look(c1_k, [end_k], SEEN, at(9, 31), **change_k),
            step_turn(t1_k, at(10, 15), TURN),
            step_turn(t2_k, at(10, 16), TURN, proof=all_say(confirmed_who, "seen", c1_k)),
            step_turned(t2_k, survivors, {"confirmed": "2"}),
            look(c2_k, [], SEEN, at(10, 17)), step_show(c2_k, survivors), step_cover(c2_k, survivors, 2)],
            f"Non-confirming survivor in {label} signs T1, then accepts T2 with 2q - n counted seen statements and covers C2.", member=seen_only_member, book=old_book, not_accepted=revoked_k))

    # second review, case 13: payment before member change survives takeover; nothing follows members in the old term; payment is not repeated in new term
    h2 = {"size": "2", "root": root([digest(E0), digest(pay)])}
    new2, end2 = next_term([E0, pay], at(9, 30), issued_at=at(9, 10), nonce="book-after-pay")
    change2 = {"next_book": new2, "consents": consents(new2), "ready": ready(new2, h2, new2["members"])}
    c_both = head([E0, pay, end2], R1, at(9, 31))
    t1_short = turn([E0], at(10, 15), 1, B, at(9, 1))
    t2_both = turn([E0, pay, end2], at(10, 16), 2, B, at(9, 1))
    c2_both = head([E0, pay, end2], R1, at(10, 17), 2, B)
    after_turn = entry(3, "turn", at(10, 17), records=[digest(t2_both)])
    after_post = {**E3, "position": "3", "recorded_at": at(10, 17)}
    sends_both = {**NOT_NOW, "sends": {
        "covered": {"checkpoint": c1, "cosigns": all_say((A, B, C), "checkpoint", c1)},
        "turn": None,
        "confirmed": {"checkpoint": c_both, "cosigns": all_say((A, B, C), "seen", c_both)},
        "entries": [pay, end2],
        "papers": {digest(ORDER): ORDER, digest(new2): new2, "consents": change2["consents"], "ready": change2["ready"]},
    }}
    out.append(story("payment-before-member-change-survives-takeover", [16, 17, 20, 21], begin + [
        look(c_both, ["payment", end2], SEEN, at(9, 31), **change2), step_show(c_both, (A, B, C)),
        step_turn(t1_short, at(10, 15), sends_both),
        step_turn(t2_both, at(10, 16), TURN),
        step_turned(t2_both, (B, C, D), {"confirmed": "3"}),
        look(head([E0, pay, end2, after_turn], R1, at(10, 17), 2, B), [after_turn], ENDED, at(10, 17)),
        look(head([E0, pay, end2, after_post], R1, at(10, 17), 2, B), [after_post], ENDED, at(10, 17)),
        look(c2_both, [], SEEN, at(10, 17)), step_show(c2_both, (B, C, D)), step_cover(c2_both, (B, C, D), 3)],
        "Payment at position 1 before members at position 2 is sent back on refusal, survives takeover, and no entry may follow members in term 0.", member=C, book="book"))
    dup_pay = {**pay, "position": "3", "recorded_at": at(10, 20)}
    fresh_e3 = {**E3, "position": "3", "recorded_at": at(10, 20)}
    r_after_e3 = [balance(BUYER, "free", 3800), balance(BUYER, "held", 1200), balance(FRIEND, "free", 100), balance("own", "free", -5100), name_row(BANK, 0), name_row(SCOPE, 1), name_row(QUOTE, 1, QUOTE_ENDS), name_row(CASH, 3), SPENT_ROW]
    out.append(story("payment-before-member-change-not-repeated-in-new-term", [20, 21, 41], [
        look(head([E0, pay, end2, dup_pay], R1, at(10, 21), term=1), [dup_pay], NOT_NOW, at(10, 21)),
        look(head([E0, pay, end2, fresh_e3], r_after_e3, at(10, 21), term=1), [fresh_e3], SEEN, at(10, 21))],
        "The payment confirmed before members is in the state of term 1 and cannot be entered a second time.", member=NEW, book=new2, holds=[E0, pay, end2], covered=at(10, 17)))
    return out


def older_entries():
    entries = DAY[:3] + [next_term(DAY[:3])[1]]
    old, present, names = head(DAY[:2], R1, at(10, 1)), head(entries, R2_AT_NOON, at(12, 1), term=1), [digest(e) for e in entries]
    stolen = head([E0, {**E1, "nonce": "stolen"}], R1, at(10, 1))
    equal = head(DAY[:2], R1, at(10, 21), 1, B)
    cases = [case("payment-before-the-change", [23], {"do": "act"}, "The service heard of the new members first.", certified=old, present=present, tiles=path(names, 1)),
             case("present-one-is-as-long", [23], {"do": "act"}, "The new epoch has begun and entered nothing yet.", certified=old, present=equal, tiles=path(DAY_NAMES[:2], 1)),
             case("equal-sizes-need-no-path", [6, 23], {"do": "act"}, certified=old, present=equal, tiles=[]),
             case("equal-sizes-different-roots", [6, 23, 24], CONFLICT, certified=stolen, present=equal, tiles=[]),
             case("equal-sizes-with-a-wrong-path", [6, 23], WRONG, certified=old, present=equal, tiles=path(DAY_NAMES, 1)),
             case("checkpoint-of-a-previous-epoch", [23], {"do": "wait"}, certified=equal, present=old, tiles=path(DAY_NAMES[:2], 1)),
             case("checkpoint-of-a-previous-term", [23], {"do": "wait"}, certified=present, present={**present, "term": "0", "epoch": "2"}, tiles=path(names, 3)),
             case("another-book-with-the-same-root", [23], WRONG, certified=old, present={**equal, "book": GB}, tiles=path(DAY_NAMES[:2], 1)),
             case("nobody-answers", [23], {"do": "wait"}, certified=old, present=None, tiles=[]),
             case("present-one-is-shorter", [23], {"do": "wait"}, certified=old, present=head(DAY[:1], R0, at(9, 1)), tiles=[]),
             case("made-with-stolen-keys", [23, 24], CONFLICT, "Old keys certify an entry that the present history does not have.", certified=stolen, present=present, tiles=path(names, 1)),
             case("wrong-path", [6, 23], WRONG, certified=old, present=present, tiles=path(DAY_NAMES, 1)),
             case("false-head-with-ended-keys", [14, 23, 24], NOT_YOU, "A false head of epoch 0 with ended keys is refused and does not cause BOOK_CONFLICT.",
                  certified={"turn": None, "checkpoint": stolen, "cosigns": all_say((A, B, C), "checkpoint", stolen)},
                  present=head(DAY[:3], R2, at(11, 1), epoch=1, writer=B), tiles=path(DAY_NAMES[:3], 1), term=FIRST,
                  not_accepted=[digest(c) for c in all_say((A, B, C), "checkpoint", stolen)])]
    write("older-entries", "What a service does with the certificate of an older term or epoch. certified is its covered checkpoint, present is the covered checkpoint offered as current or null. "
          "tiles is the path of the last entry of the older history in the present one. It can be empty for equal sizes.", cases)


def conflicts():
    c2, c3, other = head(DAY[:2], R1, at(10, 1)), head(DAY[:3], R2, at(11, 1)), {**E1, "nonce": "other"}
    c2x, c3x = head([E0, other], R1, at(10, 1)), head([E0, other, E2], R2, at(11, 1))
    names, names_x = DAY_NAMES[:3], [digest(e) for e in (E0, other, E2)]
    t1, t2 = turn(DAY[:2], at(10, 20), covered=at(9, 1)), turn(DAY[:2], at(10, 21), covered=at(9, 1))
    new, end = next_term(DAY[:3])
    line, one = DAY[:3] + [end], [digest(e) for e in DAY[:3] + [end]]
    later, other_end = head(line, R2_AT_NOON, at(12, 1), term=1), head(DAY[:3] + [{**end, "nonce": "x"}], R2_AT_NOON, at(12, 1), term=1)
    rows = (("one-extends-the-other", c2, c3, path(names, 1), False), ("neither-extends-the-other", c2, c3x, path(names_x, 1), True), ("two-of-one-size", c2, c2x, path(names_x[:2], 1), True),
            ("same-history-later", c2, {**c2, "issued_at": at(10, 30)}, path(names[:2], 1), False), ("two-turns-for-one-epoch", t1, t2, [], True), ("turns-for-two-epochs", t1, {**t2, "epoch": "2"}, [], False),
            ("one-turn-twice", t1, t1, [], False), ("two-entries-at-one-position", E1, other, [], True), ("one-entry-twice", E1, E1, [], False), ("entries-at-two-positions", E1, E2, [], False),
            ("former-members-contradict-their-end", c2x, later, path(one, 1), True, "1"), ("two-of-an-ended-term", c2, c2x, path(names_x[:2], 1), True, "1"), ("two-turns-of-an-ended-term", t1, t2, [], True, "1"),
            ("former-members-and-an-unknown-end", c2x, later, path(one, 1), True), ("two-of-the-present-term", later, other_end, path(one[:3] + [digest({**end, "nonce": "x"})], 3), True, "1"))
    takes_over = lambda number, keeper=KEEPER, last="shop ledger, block 9", **k: book_record(carried={"last": last, "state": state([]), "keeper": keeper}, nonce="takes-over-%d" % number, **k)
    agreed = lambda record, *more: {"record": record, "consents": consents(record) + consents(record, list(more))}
    one_book, same_book, other_book = agreed(takes_over(1), KEEPER), agreed(takes_over(1), KEEPER), agreed(takes_over(2), KEEPER)
    taken_over = [case(what, [48], expect, note, carried=[one_book, second]) for what, second, expect, note in (
        ("keeper-agrees-to-two-books", other_book, {"keeper_at_fault": True}, "The same balances would be owed twice."), ("keeper-agrees-to-one-book", same_book, {"keeper_at_fault": False}, None),
        ("keeper-writes-the-second-book", agreed(takes_over(3, issuer=KEEPER, writers=[KEEPER, B])), {"keeper_at_fault": True}, "The issuer of a book record agrees with its signature."),
        ("another-last-entry", agreed(takes_over(4, last="laboratory, block 9"), KEEPER), {"keeper_at_fault": False}, "The keeper kept two older ledgers."),
        ("another-keeper", agreed(takes_over(5, STRANGER), STRANGER), {"keeper_at_fault": False}, None), ("keeper-did-not-agree", agreed(takes_over(6)), NOT_YOU, None))]
    t1_valid = {"record": t1, "cosigns": all_say((A, B, C), "turn", t1)}
    t2_ended = {"record": t2, "cosigns": all_say((A, B, C), "turn", t2)}
    ended_turn = [case("second-turn-only-with-ended-keys", [14, 15, 24], {"fault": False, "stops": False}, "The second turn for epoch 1 has only ended keys, so it is not valid and the book goes on.",
                       first=t1_valid, second=t2_ended, tiles=[], confirmed_term="0", term=FIRST, not_accepted=[digest(c) for c in t2_ended["cosigns"]])]
    back = paid_out("outside:bank/back 17", FROM_BANK, 5000)
    witness = (("one-payment-for-two-books", FROM_BANK, {**FROM_BANK, "book": name("book n")}, True), ("one-payment-for-two-accounts", FROM_BANK, {**FROM_BANK, "account": FRIEND}, True), ("one-payment-with-two-amounts", FROM_BANK, paid_in(BANK, BUYER, 5001), True),
               ("one-payment-stated-again", FROM_BANK, {**FROM_BANK, "issued_at": at(9)}, False), ("two-payments", FROM_BANK, FROM_CASH, False), ("one-return-with-two-amounts", back, {**back, "amount": {**EUR, "amount": "4999"}}, True),
               ("one-payment-with-two-dates", FROM_BANK, {**FROM_BANK, "reversible_until": at(9, day=20)}, True), ("one-return-of-two-payments", back, {**back, "for": digest(FROM_CASH)}, True))
    rescue, again, names_g = rescued(G_LINE[:2], at(10, 1), nonce="rescue-2"), rescued(G_LINE[:2], at(10, 1), nonce="rescue-x"), [digest(e) for e in G_LINE]
    other_g, (g1, g2, g3) = head([G0, {**G1, "nonce": "other"}], R1, at(10, 1), book=GB), G_SEALS
    of_planned, end_g = planned_change(G_LINE[:2])
    ends_g = [G_LINE[:2] + [{**G_NEXT, "position": "2", "nonce": x}] for x in ("n2", "x")]
    later_g = [head(line_g, R_NEXT, at(12, 11, day=4), term=1, book=GB) for line_g in ends_g]
    after = []
    for what, a, b, tiles, fault, newest in (
            ("two-rescues-of-one-term", rescue, again, [], True, "0"), ("one-rescue-twice", rescue, rescue, [], False, "0"), ("rescue-and-a-longer-covered-history", rescue, g3, path(names_g, 1), True, "0"), ("rescue-and-a-longer-one-that-comes-late", rescue, g3, path(names_g, 1), True, "1"),
            ("rescue-and-its-own-history", rescue, g2, path(names_g[:2], 1), False, "0"), ("rescue-and-a-shorter-covered-history", rescue, g1, path(names_g[:2], 0), False, "0"), ("rescue-and-a-history-that-contradicts-it", rescue, other_g, path(names_g[:2], 1), True, "1"),
            ("rescue-and-a-covered-change-of-members", rescue, end_g, [], True, "0"), ("rescue-and-a-checkpoint-of-its-own-term", rescue, later_g[0], path([digest(e) for e in ends_g[0]], 1), False, "1"),
            ("two-histories-of-a-halted-term", g2, other_g, path([digest(G0), digest({**G1, "nonce": "other"})], 1), True, "1"), ("two-histories-of-a-rescued-term", *later_g, path([digest(e) for e in ends_g[1]], 2), True, "1")):
        after.append(case(what, [24], {"fault": fault, "stops": fault}, "The rescue belongs to term 0, which it ended. A fault in a term that ended through a rescue stops the later terms too." if what == "rescue-and-a-longer-one-that-comes-late" else None, first=a, second=b, tiles=tiles, confirmed_term=newest, rescued_terms=["0"]))
    with_end = G_LINE[:2] + [end_g]
    names_end = [digest(e) for e in with_end + [G2]]
    for what, a, tiles, fault, note in (("rescue-that-completed-a-change-and-its-own-history", head(with_end, R1, at(12, 1), book=GB), path(names_end[:3], 2), False, "Its book record has no from. The history stands in the statements stop."),
                                        ("rescue-that-completed-a-change-and-a-longer-covered-history", head(with_end + [G2], R2, at(12, 1), book=GB), path(names_end, 2), True, None), ("rescue-that-completed-a-change-and-a-history-without-it", g3, path(names_end[:3], 2), True, None)):
        after.append(case(what, [24, 60], {"fault": fault, "stops": fault}, note, first=of_planned, second=a, tiles=tiles, confirmed_term="0", rescued_terms=["0"], **{"from": place(with_end)}))
    witnesses = after + [case(what, [53], {"fault": fault}, first=a, second=b, tiles=[]) for what, a, b, fault in witness]
    witnesses.append(case("one-payment-stated-by-two-witnesses", [53], {"fault": False}, "One of them is wrong. The pair does not say which one, so it proves nothing against either.", first=FROM_BANK, second={**FROM_BANK, "issuer": STRANGER, "book": name("book n")}, tiles=[]))
    evidence = dict(first=E1, second=other, confirmed_term="1", tiles=[])
    both = {"fault": True, "stops": True}
    more = [
        case("entries-covered-before-a-confirmed-change", [24], {"fault": True, "stops": False},
             covered_in=["0", "0"], **evidence),
        case("entries-covered-before-a-rescue", [24], both, covered_in=["0", "0"], rescued_terms=["0"], **evidence),
        case("missing-terms-of-covering-checkpoints", [24], MISSING, **evidence),
        case("covered-change-then-a-rescue", [24], both, first=end_g, second=rescue, confirmed_term="0",
             tiles=[], rescued_terms=["0"]),
    ]
    write("conflicts", "Whether two proven statements of one book, or two statements of a witness, prove a fault, and for a book whether the reader then refuses new statements of this book. confirmed_term is the newest term that it had confirmed before. For checkpoints, tiles is the path of the last entry of the shorter history in the longer one. All are covered or valid. "
          "carried has two first book records with their consents. The reader checks the consents, and keeper_at_fault says whether the keeper of the older ledger agreed to two books. For a pair of entries, covered_in gives the terms of the two covering checkpoints. A wwap.book record is that of a valid rescue, and rescued_terms has the terms that ended through one. from is the history in the statements stop of a rescue that completed a planned change.",
          taken_over + [case(what, [24], {"fault": fault, "stops": fault and not (what.startswith(("former", "two")) and "ended" in what or what == "former-members-contradict-their-end")}, first=a, second=b, tiles=t, confirmed_term=(term or ["0"])[0]) for what, a, b, t, fault, *term in rows] + ended_turn + witnesses + more)


# Payments between books
P, Q, CLEAR, OTHER = name("book p"), name("book n"), name("clearing book"), name("book x")


def most(amount, *books):
    """The member limits of rules, with one amount for each of these books."""
    return [{"book": b, **EUR, "amount": str(amount)} for b in sorted(books)]


def transfer(**k):
    return {"type": "wwap.transfer", "version": 1, "transfer_id": "t1", "issuer": BUYER, "book": P, "via": [], "to_book": Q, "to_account": MAKER, "amount": {**EUR, "amount": "700"}, "fee": "0", "for": None, "issued_at": at(9),
            "expires_at": at(12), **k, **SIGNED}


def link(book, sequence, **k):
    return {"book": book, "sequence": str(sequence), **k}


def out(position, when, record, sequence, limit, book=P, to=None, price=0):
    to, amount, asset = to or record["to_book"], int(record["amount"]["amount"]), {m: record["amount"][m] for m in EUR}
    counted = called(N(["wwap.transfer", record["issuer"], record["transfer_id"]]), None, record["expires_at"])
    return entry(position, "out", when, book, records=sorted([digest(record), digest(limit)]), names=[counted], by=record["issuer"], to=link(to, sequence, account=record["issuer"], entry=None, open=None),
                 postings=postings((record["issuer"], "free", -amount - price, asset), ("book:" + to, "held", amount, asset), *([("own", "free", price, asset)] if price else [])))


def came(sent, refused_now, still=None):
    """still has the open numbers after the decision, when one before it is missing."""
    number = sent["to"]["sequence"]
    return {"from": link(sent["book"], number, entry=digest(sent), open=still or [str(int(number) + 1)], refused=str(refused_now))}


def taken_in(position, when, record, sent, refused_before=0, book=Q, still=None):
    amount, asset = int(record["amount"]["amount"]), {m: record["amount"][m] for m in EUR}
    return entry(position, "in", when, book, records=[digest(record)], **came(sent, refused_before, still), postings=postings((record["to_account"], "free", amount, asset), ("book:" + sent["book"], "free", -amount, asset)))


def refusal(position, when, record, sent, refused_now=1, book=Q, still=None):
    return entry(position, "refused", when, book, records=[digest(record)], **came(sent, refused_now, still))


def back(position, when, record, sent, decision):
    amount, to = int(record["amount"]["amount"]), sent["to"]
    return entry(position, "back", when, sent["book"], to=link(to["book"], to["sequence"], account=to["account"], entry=digest(decision), open=None), postings=postings(("book:" + to["book"], "held", -amount), (to["account"], "free", amount)))


def settled(position, when, sent, decision, amount):
    to = "book:" + sent["to"]["book"]
    return entry(position, "taken", when, sent["book"], to=link(sent["to"]["book"], sent["to"]["sequence"], account=None, entry=digest(decision), open=decision["from"]["open"]), postings=postings((to, "held", -amount), (to, "free", amount)))


def outside_step(position, when, papers, names, moves, book=BOOK, **k):
    """One step of section 4.1. papers are the signed records behind it, and names has the name and the last entry of each payment."""
    return entry(position, "post", when, book, records=sorted(digest(p) for p in papers), names=by_name(*(called(*n) for n in names)), postings=postings(*moves), **k)


def opening(book, account, amount, limits):
    """What a witness says, and the first two entries of a book: money for one account, and its limits for others."""
    seen = paid_in("outside:bank/opening", account, amount, book)
    return (seen, entry(0, "post", at(8), book, records=[digest(seen)], names=[called(seen["name"])], postings=postings((account, "free", amount), ("own", "free", -amount))),
            entry(1, "limit", at(8), book, limits=sorted(({"book": b, **EUR, "amount": str(x)} for b, x in limits), key=lambda x: x["book"])))


def limit_row(book, amount):
    return {"row": "limit", "book": book, **EUR, "amount": str(amount)}


def counters(book, sent=0, returned=0, taken=0, refused_now=0, still=None):
    """taken is the next number of the other book when none before it is open. Otherwise still has the open numbers."""
    return {"row": "book", "book": book, "sent": str(sent), "returned": str(returned), "refused": str(refused_now), "open": still or [str(taken)]}


def transit(book, sequence, account, amount):
    return {"row": "transit", "book": book, "sequence": str(sequence), "account": account, **EUR, "amount": str(amount)}


def at_book(book, item, expect, *shown, **more):
    """Enter an entry in one of the books, which holds these records of others."""
    return {"do": "enter-at", "book": book, "entry": item, "shown": list(shown), **more, "expect": {"rows": sorted(expect, key=canonical)} if isinstance(expect, list) else expect}


ENTER_AT = ("rules are those of every book of the case. shown names the records that the book holds for this entry: signed records, and entries of its own or of other books whose certificates it has checked. "
            "doubt says that the member has a reason of its own to refuse a payment, such as a failed comparison. unproven names the records whose signature does not verify at this book. rows are all rows of this book after the entry except those of names. All other signatures are good.")


def outside():
    """Money from outside in one book, in every order in which it can become final or be taken back."""
    later, soon, end = at(9, day=20), at(8, 59, 59, day=20), at(9, day=20)
    IN, BACK, REST, OUT = "outside:bank/1/17", "outside:bank/1/18", "outside:bank/1/19", "outside:bank/1/20"
    big, small, open_end = paid_in(IN, BUYER, 5000, until=end), paid_in(IN, BUYER, 2000, until=end), paid_in(IN, BUYER, 2000, until=None)
    free, held = (lambda who, x: (who, "free", x)), (lambda who, x: (who, "held", x))
    has, sets, gone, risk, late = (lambda who, x: balance(who, "free", x)), (lambda who, x: balance(who, "held", x)), (lambda x: balance("missing", "free", -x)), (lambda x: balance("reversible", "free", -x)), (lambda x: balance("reversible", "held", -x))
    own, cases = (lambda x: balance("own", "free", x)), []

    def add(what, rules, steps, note=None, book_rules=None):
        cases.append(story(what, rules, steps, note, books=[BOOK], writers=FIRST["writers"], rules=book_rules or RULES))
    go = lambda item, expect, *shown: at_book(BOOK, item, expect, *shown)
    told = lambda reversible, missing, *rows: {"rows": sorted(rows, key=canonical), "outside": [{**EUR, "reversible": str(reversible), "missing": str(missing)}] if reversible or missing else []}

    def comes(record, how, position=0, when=at(9)):
        """how is own, held or free: final, waiting or to be used at once."""
        amount, part = int(record["amount"]["amount"]), "held" if how == "held" else "free"
        return outside_step(position, when, [record], [(record["name"], None)], [("own" if how == "own" else "reversible", part, -amount), (record["account"], part, amount)])

    def returns(position, when, record, amount, last, what=BACK, falls=(), stands="free", **k):
        """The return of a payment. falls lists what goes down."""
        paper = paid_out(what, record, amount, **k)
        return paper, outside_step(position, when, [paper, record], [(what, None), (record["name"], str(last))], [("own" if stands == "own" else "reversible", "held" if stands == "held" else "free", amount), *falls])
    pays = lambda position, who, to, amount, part="free", when=at(10): entry(position, "post", when, records=[digest(ORDER)], names=[called(N(["wwap.acceptance", MAKER, who, "order-7"]))], by=who, postings=postings((who, "free", -amount), (to, part, amount)))
    order = {**ORDER, "caller": FRIEND}
    waits, used, lent = comes(big, "held"), comes(small, "free"), go(comes(small, "free"), told(2000, 0, has(BUYER, 2000), risk(2000)), small)
    waiting = go(waits, told(0, 0, sets(BUYER, 5000), late(5000)), big)
    b_held, e_held = returns(1, at(11), big, 5000, 0, falls=[held(BUYER, -5000)], stands="held")
    all_back = go(e_held, told(0, 0), b_held, big)
    # Waiting, used at once, and final
    final = outside_step(1, later, [big], [(IN, "0")], [held(BUYER, -5000), free(BUYER, 5000), free("own", -5000), held("reversible", 5000)])
    add("waits-until-it-is-final", [53, 54], [waiting, go(pays(1, BUYER, MAKER, 1), FUNDS, ORDER), go(pays(1, BUYER, BUYER, 1, "held"), FUNDS, ORDER), go({**final, "recorded_at": soon}, NOT_NOW, big), go(final, told(0, 0, has(BUYER, 5000), own(-5000)), big),
                                              go(pays(2, BUYER, MAKER, 1, when=at(10, day=20)), told(0, 0, has(BUYER, 4999), has(MAKER, 1), own(-5000)), ORDER)], "Before its end the money pays for nothing, not even a hold. One second earlier it is not final yet.")
    ends = outside_step(1, later, [small], [(IN, "0")], [free("own", -2000), free("reversible", 2000)])
    add("used-at-once-and-final-later", [54, 56], [lent, go({**ends, "recorded_at": soon}, NOT_NOW, small), go(ends, told(0, 0, has(BUYER, 2000), own(-2000)), small), go({**ends, "position": "2", "names": [called(IN, "1")]}, WRONG, small)], "The record keeper carries the risk from 09:00 on. A payment becomes final once.")
    add("used-above-the-amount-in-the-rules", [52, 54], [go(comes(big, "free"), FUNDS, big), waiting], "The rules let 3000 be used early. The payment of 5000 waits.")
    dollars = paid_in(IN, BUYER, 1, asset={"asset_id": "fiat:USD", "exponent": 6}, until=end)
    in_dollars = outside_step(0, at(9), [dollars], [(IN, None)], [])
    add("used-in-an-asset-that-the-rules-do-not-list", [52, 54], [go({**in_dollars, "postings": sorted([money(BUYER, "free", 1, {"asset_id": "fiat:USD", "exponent": 6}), money("reversible", "free", -1, {"asset_id": "fiat:USD", "exponent": 6})], key=lambda p: p["account"])}, FUNDS, dollars)])
    can_wait = comes(small, "held")
    lends = outside_step(1, at(10), [small], [(IN, "0")], [held(BUYER, -2000), free(BUYER, 2000), free("reversible", -2000), held("reversible", 2000)])
    add("waited-and-is-used-before-its-end", [54], [go(can_wait, told(0, 0, sets(BUYER, 2000), late(2000)), small), go({**lends, "recorded_at": later}, WRONG, small), go(lends, told(2000, 0, has(BUYER, 2000), risk(2000)), small),
                                                   go(outside_step(2, later, [small], [(IN, "1")], [free("own", -2000), free("reversible", 2000)]), told(0, 0, has(BUYER, 2000), own(-2000)), small)])
    add("called-final-although-it-is-not", [54], [go(comes(small, "own"), NOT_YOU, small)], "The writer hides that the bank can still take the money back.")
    add("called-reversible-although-it-is-final", [54], [go(comes(small, "free", when=later), NOT_YOU, small), go(comes(small, "own", when=later), told(0, 0, has(BUYER, 2000), own(-2000)), small)])
    add("rule-without-an-end", [53, 54], [go(comes(open_end, "own", when="2099-01-01T00:00:00Z"), NOT_YOU, open_end), go(comes(open_end, "held"), told(0, 0, sets(BUYER, 2000), late(2000)), open_end),
                                          go(outside_step(1, "2099-01-01T00:00:00Z", [open_end], [(IN, "0")], [held(BUYER, -2000), free(BUYER, 2000), free("own", -2000), held("reversible", 2000)]), NOT_NOW, open_end)], "No date makes this payment final. It waits, or the record keeper carries the risk.")
    second = paid_in(REST, FRIEND, 10, until=end)
    pair = lambda *records: outside_step(0, at(9), records, [(r["name"], None) for r in records], [m for r in records for m in ((r["account"], "free", int(r["amount"]["amount"])),)] + [free("own" if records[0]["reversible_until"] == at(8) else "reversible", -sum(int(r["amount"]["amount"]) for r in records))])
    f1, f2 = paid_in(IN, BUYER, 20), paid_in(REST, FRIEND, 10)
    add("two-final-payments-in-one-entry", [54], [go(pair(f1, f2), told(0, 0, has(BUYER, 20), has(FRIEND, 10), own(-30)), f1, f2)])
    add("two-payments-that-are-not-final-in-one-entry", [54], [go(pair(small, second), NOT_YOU, small, second)])
    add("owner-signs-that-it-paid", [5, 53], [go(comes({**small, "issuer": BUYER}, "free"), NOT_YOU, {**small, "issuer": BUYER})])
    for what, change in (("owner-signs-an-earlier-date", {"issuer": BUYER, "reversible_until": at(8)}), ("witness-signs-the-payment-again-with-another-rule", {"rule": "Invented rule 8"})):
        other = {**big, **change}
        add(what, [53, 54], [waiting, go({**final, "records": [digest(other)]}, NOT_YOU, other, big), go(final, told(0, 0, has(BUYER, 5000), own(-5000)), big)], "Every step rests on the record with which the payment came in.")
    two_witnesses = {**RULES, "witnesses": [{"account": "bank", "identity": WITNESS}, {"account": "cash", "identity": STRANGER}]}
    for what, record in (("witness-of-another-account", {**small, "issuer": STRANGER}), ("account-that-the-rules-do-not-list", {**small, "name": "outside:BANK/1/17"})):
        add(what, [52, 53], [go(comes(record, "free"), NOT_YOU, record)], None, two_witnesses)
    new_rules = {**RULES, "witnesses": [{"account": "bank", "identity": STRANGER}]}
    from_new = {**b_held, "issuer": STRANGER}
    add("witness-leaves-the-rules", [52, 53, 54, 55], [waiting, go(final, told(0, 0, has(BUYER, 5000), own(-5000)), big) | {"rules": new_rules}], "A payment that came in needs nothing more from its witness.")
    add("return-stated-by-the-next-witness", [52, 53, 55], [waiting, go(e_held, NOT_YOU, b_held, big) | {"rules": new_rules}, go({**e_held, "records": sorted([digest(from_new), digest(big)])}, told(0, 0), from_new, big) | {"rules": new_rules}])
    add("name-of-a-payment-outside-with-an-end", [41, 54], [go({**used, "names": [called(IN, None, at(9))]}, WRONG, small), lent], "With an end the same payment could come in again.")
    second_date = {**small, "reversible_until": at(8)}
    add("witness-that-stated-two-dates", [53], [go(used, NOT_YOU, small, second_date), go(comes(second_date, "own"), NOT_YOU, small, second_date)])
    add("money-of-the-record-keeper-moves-for-no-reason", [5], [lent, go({**pays(1, "reversible", MAKER, 5), "by": BUYER}, NOT_YOU, ORDER), go({**pays(1, "missing", MAKER, 5), "by": BUYER}, NOT_YOU, ORDER)])
    # Taken back
    add("taken-back-while-it-waits", [55], [waiting, all_back], "Nobody could use the money, so nobody loses any.")
    two_back, late_back = returns(1, later, small, 2000, 0, falls=[held(BUYER, -2000)], stands="held")
    add("return-is-known-before-the-last-step", [54, 55], [waiting, go(final, NOT_NOW, b_held, big), go({**e_held, "recorded_at": later}, told(0, 0), b_held, big)], "The writer knows that the bank took the money back and still wants to enter it as final. First comes the return.")
    add("return-is-known-before-the-money-is-used", [54, 55], [go(can_wait, told(0, 0, sets(BUYER, 2000), late(2000)), small), go(lends, NOT_NOW, small, two_back), go({**late_back, "recorded_at": at(11)}, told(0, 0), two_back, small)])
    add("return-is-known-before-the-payment-came-in", [54, 55], [go(comes(small, "own", when=later), NOT_YOU, small, two_back), go(comes(small, "free"), NOT_YOU, small, two_back), go(comes(small, "held", when=later), told(0, 0, sets(BUYER, 2000), late(2000)), small, two_back), go(late_back, told(0, 0), two_back, small)],
        "It can only wait, also after its date, until the return is entered.")
    part_back, first_part = returns(1, later, small, 500, 0, falls=[held(BUYER, -500)], stands="held")
    rest_is_final = outside_step(2, later, [small], [(IN, "1")], [held(BUYER, -1500), free(BUYER, 1500), free("own", -1500), held("reversible", 1500)])
    add("a-part-is-known-to-be-taken-back", [54, 55], [go(can_wait, told(0, 0, sets(BUYER, 2000), late(2000)), small), go(outside_step(1, later, [small], [(IN, "0")], [held(BUYER, -2000), free(BUYER, 2000), free("own", -2000), held("reversible", 2000)]), NOT_NOW, small, part_back),
                                                       go(first_part, told(0, 0, sets(BUYER, 1500), late(1500)), part_back, small), go(rest_is_final, told(0, 0, has(BUYER, 1500), own(-1500)), small, part_back)])
    b_free, e_free = returns(1, at(11), small, 2000, 0, falls=[free(BUYER, -2000)])
    add("taken-back-while-it-is-free", [55, 56], [lent, go(e_free, told(0, 0), b_free, small), go({**e_free, "position": "2", "names": by_name(called(BACK, "1"), called(IN, "1"))}, NOT_NOW, b_free, small), go({**e_free, "position": "2", "names": by_name(called(BACK), called(IN, "1"))}, NOT_NOW, b_free, small)],
        "The bank sends the same message twice.")
    on_hold = go(pays(1, BUYER, BUYER, 1200, "held"), told(2000, 0, has(BUYER, 800), sets(BUYER, 1200), risk(2000)), ORDER)
    b_spent, e_spent = returns(2, at(11), small, 2000, 1, falls=[free(BUYER, -800), free("missing", -1200)])
    e_spent = {**e_spent, "names": by_name(called(BACK), called(IN, "0"))}
    wrong = lambda *falls: go({**e_spent, "postings": postings(free("reversible", 2000), *falls)}, WRONG, b_spent, small)
    after_hold = go(e_spent, told(0, 1200, sets(BUYER, 1200), gone(1200)), b_spent, small)
    release = entry(3, "post", at(12), records=[digest(EVENT)], by=MAKER, postings=postings((BUYER, "held", -1200), (MAKER, "free", 1200)))
    released = go(release, told(0, 1200, has(MAKER, 1200), gone(1200)), EVENT)
    add("taken-back-while-an-order-is-on-hold", [55, 56], [lent, on_hold, wrong(held(BUYER, -1200), free(BUYER, -800)), wrong(free("missing", -2000)), after_hold, released],
        "This is the case for which there was no entry before. The hold stays and its payee is paid. The record keeper lacks 1200, and everybody sees it. Taking the hold or sparing the owner is refused.")
    paid = go(pays(1, BUYER, MAKER, 2000), told(2000, 0, has(MAKER, 2000), risk(2000)), ORDER)
    b_all, e_all = returns(2, at(11), small, 2000, 0, falls=[free("missing", -2000)])
    all_gone = go(e_all, told(0, 2000, has(MAKER, 2000), gone(2000)), b_all, small)
    add("taken-back-after-it-was-paid-on", [55, 56], [lent, paid, go({**e_all, "postings": postings(free("reversible", 2000), free(MAKER, -2000))}, WRONG, b_all, small), all_gone], "The payee keeps the money. It did not know the bank of the payer.")
    b_one, e_one = returns(1, at(11), small, 500, 0, falls=[free(BUYER, -500)])
    b_two, e_two = returns(2, at(12), small, 1500, 1, REST, [free(BUYER, -1500)])
    one_part = go(e_one, told(1500, 0, has(BUYER, 1500), risk(1500)), b_one, small)
    add("taken-back-in-two-parts", [55], [lent, one_part, go(e_two, told(0, 0), b_two, small)])
    other_money = paid_in("outside:bank/1/16", BUYER, 700)
    b_again = paid_out(REST, small, 2000)
    chargeback = lambda *moves: outside_step(3, at(12), [b_again, small], [(REST, None), (IN, "2")], moves)
    refunded, only_other = outside_step(2, at(11), [b_free, small], [(BACK, None), (IN, "1")], [held("reversible", 2000), held(BUYER, -2000)]), go(comes(other_money, "own"), told(0, 0, has(BUYER, 700), own(-700)), other_money)
    add("more-is-taken-back-than-came", [55, 56], [only_other, go({**can_wait, "position": "1"}, told(0, 0, has(BUYER, 700), sets(BUYER, 2000), own(-700), late(2000)), small), go(refunded, told(0, 0, has(BUYER, 700), own(-700)), b_free, small),
                                                   go(chargeback(free("own", 2000), free(BUYER, -700), free("missing", -1300)), WRONG, b_again, small), go(chargeback(free("own", 2000), free("missing", -2000)), told(0, 2000, has(BUYER, 700), own(1300), gone(2000)), b_again, small)],
        "The money was sent back, and the bank takes it back once more. 2000 came and 4000 left. The part above the payment is the loss of the record keeper.")
    b_more, e_more = returns(2, at(12), small, 1501, 1, REST, [free(BUYER, -1500), free("own", 1), free("missing", -1)])
    e_more = {**e_more, "postings": postings(free("reversible", 1500), free(BUYER, -1500), free("own", 1), free("missing", -1))}
    add("a-part-is-more-than-what-is-left", [55, 56], [lent, one_part, go({**e_more, "postings": postings(free("reversible", 1501), free(BUYER, -1500), free("missing", -1))}, WRONG, b_more, small), go(e_more, told(0, 1, own(1), gone(1)), b_more, small)])
    add("a-part-is-taken-back-and-the-rest-becomes-final", [54, 55], [lent, one_part, go({**ends, "position": "2", "names": [called(IN, "1")]}, WRONG, small), go(outside_step(2, later, [small], [(IN, "1")], [free("own", -1500), free("reversible", 1500)]), told(0, 0, has(BUYER, 1500), own(-1500)), small)])
    long_after = "2028-08-22T09:00:00Z"
    b_late, e_late = returns(4, long_after, small, 2000, 3, falls=[free("missing", -2000)], stands="own")
    buys = {**pays(1, BUYER, BUYER, 1200, "held"), "names": [called(SCOPE)]}
    delivered = {**release, "position": "2", "recorded_at": at(11), "names": [called(SCOPE, "1", at(12))]}
    add("taken-back-after-540-days", [41, 54, 55], [lent, go(buys, told(2000, 0, has(BUYER, 800), sets(BUYER, 1200), risk(2000)), ORDER), go(delivered, told(2000, 0, has(BUYER, 800), has(MAKER, 1200), risk(2000)), EVENT),
                                                    go({**ends, "position": "3"}, told(0, 0, has(BUYER, 800), has(MAKER, 1200), own(-2000)), small), 
                                                    go({**e_late, "postings": postings(free("own", 2000), free(BUYER, -800), free("missing", -1200))}, WRONG, b_late, small), go(e_late, told(0, 2000, has(BUYER, 800), has(MAKER, 1200), gone(2000)), b_late, small)],
        "The rule of the rail had ended, so the date was wrong or the bank broke its rule. The record keeper carries this loss, and the account of the owner stays as it is.")
    b_dead, e_dead = returns(1, "2027-04-20T09:00:00Z", small, 2000, 0, falls=[free(BUYER, -2000)])
    add("taken-back-before-the-book-made-it-final", [54, 55], [lent, go(e_dead, told(0, 0), b_dead, small)], "The writer had not entered the last step yet. The amount goes up where the payment stands.")
    b_mixed, e_mixed = returns(3, at(11), small, 2000, 1, falls=[free(BUYER, -700), free("missing", -1300)])
    add("other-money-of-the-owner-goes-down-too", [55], [only_other, go(comes(small, "free", 1, at(9, 1)), told(2000, 0, has(BUYER, 2700), own(-700), risk(2000)), small),
                                                         go(pays(2, BUYER, MAKER, 2000), told(2000, 0, has(BUYER, 700), has(MAKER, 2000), own(-700), risk(2000)), ORDER), go(e_mixed, told(0, 1300, has(MAKER, 2000), own(-700), gone(1300)), b_mixed, small)])
    for what, change, expect in (("by-a-stranger", {"issuer": STRANGER}, NOT_YOU), ("from-another-account", {"account": FRIEND}, WRONG), ("of-another-payment", {"for": digest(FROM_CASH)}, WRONG), ("in-another-asset", {"amount": {**EUR, "exponent": 2, "amount": "2000"}}, WRONG), ("in-another-book", {"book": name("book n")}, NOT_YOU)):
        paper = {**b_free, **change}
        add("return-stated-" + what, [53, 55], [lent, go({**e_free, "records": sorted([digest(paper), digest(small)])}, expect, paper, small)])
    add("return-without-its-payment", [55], [lent, go(e_free, MISSING, b_free)])
    add("return-before-its-payment", [55], [go({**e_free, "position": "0", "names": by_name(called(BACK), called(IN))}, MISSING, b_free, small)], "The payment comes in first, and waits. Then it is taken back.")
    again = paid_in(OUT, BUYER, 2000)
    add("return-that-was-won-back", [53, 55], [lent, paid, all_gone, go(comes(again, "own", 3, at(12)), told(0, 2000, has(BUYER, 2000), has(MAKER, 2000), own(-2000), gone(2000)), again),
                                               go(outside_step(4, at(12, 1), [small], [(IN, "2")], [free(BUYER, -2000), free("missing", 2000)]), told(0, 0, has(MAKER, 2000), own(-2000)), small)],
        "The money comes in again as a payment of its own. The owner still owed 2000 from before, so the book moves them.")
    gift = go({**pays(3, FRIEND, BUYER, 900), "records": [digest(order)]}, told(0, 2000, has(BUYER, 900), has(FRIEND, 100), has(MAKER, 2000), own(-1000), gone(2000)), order)
    rich = paid_in("outside:bank/1/15", FRIEND, 1000)
    shifted = lambda item, by=1: {**item, "position": str(int(item["position"]) + by), "names": [{**n, "last": n["last"] and str(int(n["last"]) + by)} for n in item["names"]]}
    begin = [go(comes(rich, "own"), told(0, 0, has(FRIEND, 1000), own(-1000)), rich), go(shifted({**used, "recorded_at": at(9, 1)}), told(2000, 0, has(FRIEND, 1000), has(BUYER, 2000), own(-1000), risk(2000)), small),
             go(shifted(pays(1, BUYER, MAKER, 2000)), told(2000, 0, has(FRIEND, 1000), has(MAKER, 2000), own(-1000), risk(2000)), ORDER), go(shifted(e_all), told(0, 2000, has(FRIEND, 1000), has(MAKER, 2000), own(-1000), gone(2000)), b_all, small)]
    gift = {**gift, "entry": {**gift["entry"], "position": "4", "recorded_at": at(12)}}
    collects = lambda x, who=BUYER: outside_step(5, at(13), [small], [(IN, "3")], [free(who, -x), free("missing", x)])
    add("owner-gets-money-later", [55], begin + [gift, go(collects(100, FRIEND), WRONG, small), go(collects(901), FUNDS, small), go(collects(900), told(0, 1100, has(FRIEND, 100), has(MAKER, 2000), own(-1000), gone(1100)), small)],
        "The owner owes the record keeper 2000. Nobody else's money can be moved for it.")
    b_small, e_small = returns(2, at(11), small, 600, 0, falls=[free("missing", -600)])
    of_friend = {**small, "issuer": STRANGER, "account": FRIEND}
    add("stranger-names-somebody-else-as-the-one-who-owes", [53, 55], begin + [go({**outside_step(4, at(13), [of_friend], [(IN, "3")], [free(FRIEND, -1000), free("missing", 1000)])}, NOT_YOU, of_friend, small)])
    add("more-than-the-owner-owes", [55], [lent, paid, go(e_small, told(1400, 600, has(MAKER, 2000), risk(1400), gone(600)), b_small, small), go(comes(again, "own", 3, at(12)), told(1400, 600, has(MAKER, 2000), has(BUYER, 2000), own(-2000), risk(1400), gone(600)), again),
                                           go(outside_step(4, at(13), [small], [(IN, "2")], [free(BUYER, -601), free("missing", 601)]), WRONG, small), go(outside_step(4, at(13), [small], [(IN, "2")], [free(BUYER, -600), free("missing", 600)]), told(1400, 0, has(MAKER, 2000), has(BUYER, 1400), own(-2000), risk(1400)), small)])
    fills, too_much, unsafe = paid_in(REST, "missing", 2000), paid_in(REST, "missing", 2001), paid_in(REST, "missing", 2000, until=end)
    add("record-keeper-replaces-what-is-missing", [54, 55, 56], [lent, paid, all_gone, go(comes(unsafe, "free", 3, at(12)), NOT_YOU, unsafe), go(comes(fills, "own", 3, at(12)), told(0, 0, has(MAKER, 2000), own(-2000)), fills)], "Only money that is final replaces what is missing.")
    needed = outside_step(3, at(12), [too_much], [(REST, None)], [free("own", -2000), free("missing", 2000)])
    add("record-keeper-pays-in-more-than-is-missing", [54, 55], [lent, paid, all_gone, go(comes(too_much, "own", 3, at(12)), NOT_YOU, too_much), go(needed, told(0, 0, has(MAKER, 2000), own(-2000)), too_much)], "The rest is money of the record keeper and no matter of the book.")
    stolen = {**paid_out("outside:bank/1/22", rich, 400, **{"for": None}), "account": "missing", "rule": "Stolen from the account"}
    robbed = lambda who: outside_step(1, at(10), [stolen], [(stolen["name"], None)], [free("own", 400), free(who, -400)])
    add("money-is-lost-outside", [53, 55, 56], [go(comes(rich, "own"), told(0, 0, has(FRIEND, 1000), own(-1000)), rich), go(robbed(FRIEND), WRONG, stolen), go(robbed("missing"), told(0, 400, has(FRIEND, 1000), own(-600), gone(400)), stolen), go({**robbed("missing"), "position": "2", "names": [called(stolen["name"], "1")]}, NOT_NOW, stolen)],
        "A thief empties the account outside. The witness says what is lacking now, and nobody else in the book pays for it.")
    owes = go({**pays(4, FRIEND, BUYER, 900, when=at(13)), "records": [digest(order)]}, told(0, 0, has(BUYER, 900), has(FRIEND, 100), has(MAKER, 2000), own(-3000)), order)
    filled = go(outside_step(4, at(12), [fills], [(REST, None)], [free("own", -2000), free("missing", 2000)]), told(0, 0, has(FRIEND, 1000), has(MAKER, 2000), own(-3000)), fills)
    repays = lambda place: outside_step(6, at(14), [small], [(IN, "3")], [free(BUYER, -900), free(place, 900)])
    add("owner-pays-after-the-record-keeper-did", [55, 56], begin + [filled, {**owes, "entry": {**owes["entry"], "position": "5"}}, go(repays("missing"), WRONG, small), go(repays("own"), told(0, 0, has(FRIEND, 100), has(MAKER, 2000), own(-2100)), small)],
        "Nothing is missing any more, so the money of the owner goes to the record keeper.")
    more, enough = paid_in(REST, FRIEND, 1001, until=end), paid_in(REST, FRIEND, 1000, until=end)
    add("what-is-missing-counts-too", [54, 56], [lent, paid, all_gone, go(comes(more, "free", 3, at(12)), FUNDS, more), go(comes(enough, "free", 3, at(12)), told(1000, 2000, has(MAKER, 2000), has(FRIEND, 1000), risk(1000), gone(2000)), enough)],
        "Of 3000 in the rules 2000 are missing. Until they are replaced, only 1000 more can be used early.")
    add("return-needs-no-price", [52, 55], [lent, go(e_free, told(0, 0), b_free, small)], None, {**RULES, "prices": [{**EUR, "amount": "3"}]})
    # Two statements of one witness
    elsewhere = {**small, "book": name("book n")}
    add("witness-that-stated-the-payment-for-another-book", [53], [go(used, NOT_YOU, small, elsewhere), lent], "A member that holds both statements refuses. One that knows only the first cannot see it.")
    # Out
    paid_from = {"book": BOOK, "term_record": BOOK, "fee": "0"}
    out_order = {"type": "wwap.payment", "version": 1, "issuer": BUYER, "payment_id": "out-1", "record_keeper": A, "payee": A, "amount": {**EUR, "amount": "1500"}, "for": None, "issued_at": at(9), "expires_at": at(9, day=3),
                 "extensions": {"book/1": paid_from, "pay-out/1": name("where it goes")}, "critical_extensions": ["book/1", "pay-out/1"], **SIGNED}
    MATTER = N(["wwap.payment", BUYER, "out-1"])
    asks = entry(1, "post", at(10), records=[digest(out_order)], names=[called(MATTER)], by=BUYER, postings=postings(free(BUYER, -1500), held(BUYER, 1500)))
    set_aside = go(asks, told(2000, 0, has(BUYER, 500), sets(BUYER, 1500), risk(2000)), out_order)
    leaves = lambda what: {**paid_out(what, {**out_order, "book": BOOK, "account": BUYER}, 1500), "for": digest(out_order), "rule": "Ordered by the owner"}
    went, went_too = leaves(OUT), leaves("outside:bank/1/23")
    result = lambda text: [{"type": "wwap.payment-result", "version": 1, "payment_digest": digest(out_order), "issuer": A, "result": text, "recorded_at": at(11)}]
    ends_order = lambda position, last, when, *moves, paper=went, **k: outside_step(position, when, [paper, out_order], [(paper["name"], None), (MATTER, last)], moves, **k)
    sent = ends_order(2, "1", at(11), held(BUYER, -1500), free("own", 1500), results=result("booked"))
    left = go(sent, told(2000, 0, has(BUYER, 500), own(1500), risk(2000)), went, out_order)
    add("money-leaves", [53, 58], [lent, go({**asks, "postings": postings(free(BUYER, -1500), free("own", 1500))}, WRONG, out_order), set_aside, go({**sent, "postings": postings(held(BUYER, -1400), free("own", 1400))}, WRONG, went, out_order),
                                   go({**sent, "results": result("refused")}, WRONG, went, out_order), go({**sent, "results": []}, WRONG, went, out_order), left])
    keeps = lambda position, when, last="1": entry(position, "post", when, records=[digest(out_order)], names=[called(MATTER, last)], postings=postings(held(BUYER, -1500), free(BUYER, 1500)), results=result("refused"))
    stays = go(keeps(2, at(12)), told(2000, 0, has(BUYER, 2000), risk(2000)), out_order)
    add("money-that-never-left", [58], [lent, set_aside, go({**keeps(2, at(12)), "results": result("booked")}, WRONG, out_order), stays, go(keeps(3, at(12, 1), "2"), NOT_NOW, out_order), go({**asks, "position": "3", "recorded_at": at(12, 2)}, NOT_NOW, out_order)],
        "The record keeper has not sent the money and says that it will not. An order ends once, and nobody can enter it again.")
    add("money-that-never-left-in-time", [58], [lent, set_aside, go(keeps(2, at(9, day=13)), told(2000, 0, has(BUYER, 2000), risk(2000)), out_order)], "Ten days after the end of the order the record keeper has to end it, also when it does not know what became of the money.")
    second_way = ends_order(3, "2", at(12), held(BUYER, -1500), free("own", 1500), paper=went_too, results=result("booked"))
    add("one-order-leaves-twice-under-two-names", [58], [lent, set_aside, left, go(second_way, NOT_NOW, went_too, out_order), go(keeps(3, at(12), "2"), NOT_NOW, out_order)])
    add("known-to-have-left-and-called-refused", [58], [lent, set_aside, go(keeps(2, at(12)), NOT_NOW, out_order, went), left], "The writer holds the statement that the money left.")
    too_late = lambda position, last, paper: ends_order(position, last, at(13), free("own", 1500), free("missing", -1500), paper=paper)
    against_held = ends_order(3, "2", at(13), held(BUYER, -1500), free("own", 1500), results=result("booked"))
    add("money-left-although-the-order-was-refused", [56, 58], [lent, set_aside, stays, go(against_held, WRONG, went, out_order), go(too_late(3, "2", went), told(2000, 1500, has(BUYER, 2000), own(1500), risk(2000), gone(1500)), went, out_order), go(too_late(4, "3", went_too), NOT_NOW, went_too, out_order)],
        "The record keeper said that the money did not leave, and it did. The result stays, and the loss is that of the record keeper.")
    add("order-after-its-end", [58], [lent, go({**asks, "recorded_at": at(9, day=3)}, NOT_NOW, out_order)])
    add("order-out-with-an-early-end", [41, 58], [lent, go({**asks, "names": [called(MATTER, None, at(9, day=3))]}, WRONG, out_order), set_aside], "Its name never ends, so one signature of the owner moves money out once.")
    add("money-left-without-an-order", [58], [lent, go({**ends_order(1, None, at(11), free(BUYER, -1500), free("own", 1500), results=result("booked"))}, NOT_NOW, went, out_order)])
    for what, change in (("another-book", {"extensions": {**out_order["extensions"], "book/1": {**paid_from, "book": name("book n")}}}), ("another-record-keeper", {"record_keeper": STRANGER, "payee": STRANGER})):
        other = {**out_order, **change}
        add("order-out-for-" + what, [31, 58], [lent, go({**asks, "records": [digest(other)]}, WRONG, other)])
    only_waits = go(can_wait, told(0, 0, sets(BUYER, 2000), late(2000)), small)
    add("money-that-waits-cannot-leave", [54, 58], [only_waits, go(asks, FUNDS, out_order)])
    b_double, e_double = returns(3, at(12), small, 2000, 0, falls=[free(BUYER, -500), free("missing", -1500)])
    add("taken-back-after-it-left", [55, 58], [lent, set_aside, left, go(e_double, told(0, 1500, own(1500), gone(1500)), b_double, small)], "The payer has the money twice: from the way out, and from the bank. The record keeper lacks 1500.")
    b_stop, e_stop = returns(3, at(12, 5), small, 2000, 0, falls=[free(BUYER, -2000)])
    add("taken-back-before-it-left", [55, 58], [lent, set_aside, stays, go(e_stop, told(0, 0), b_stop, small)], "The record keeper hears of the return before it has sent the money. It ends the order first, so nobody loses any.")
    comes_back = paid_in("outside:bank/1/21", BUYER, 1500)
    add("money-that-left-comes-back", [53, 58], [lent, set_aside, left, go(comes(comes_back, "own", 3, at(12)), told(2000, 0, has(BUYER, 2000), risk(2000)), comes_back)], "The account outside did not exist. The money comes in like any other payment.")
    write("outside", "Money that comes from outside, waits or is used at once, becomes final, is taken back, is lost, or leaves. The rules let 3000 be used early. outside is what the next checkpoint states in outside/1, and an empty list means that it has no such extension. A step with rules is entered under these from a later term. " + ENTER_AT, cases)


def transfers():
    wp, p0, p1 = opening(P, BUYER, 5000, [(Q, 0)])
    wn, n0, n1 = opening(Q, FRIEND, 100, [(P, 1000)])
    T1, T2, T3 = transfer(), transfer(transfer_id="t2", amount={**EUR, "amount": "400"}), transfer(transfer_id="t3", amount={**EUR, "amount": "300"})
    o1, o2, o3 = out(2, at(10), T1, 0, n1), out(3, at(10, 1), T2, 1, n1), out(4, at(10, 2), T3, 2, n1)
    i1, r2, i3 = taken_in(2, at(10, 5), T1, o1), refusal(3, at(10, 6), T2, o2), taken_in(4, at(10, 7), T3, o3, 1)
    allowed = {**RULES, "limits": most(1000, P)}
    records = {"rules": allowed, "wp": wp, "wn": wn, "p0": p0, "p1": p1, "n0": n0, "n1": n1, "t1": T1, "t2": T2, "t3": T3, "o1": o1, "o2": o2, "o3": o3, "i1": i1, "r2": r2, "i3": i3}
    to, of_p = "book:" + Q, "book:" + P
    base, far = [balance("own", "free", -5000), limit_row(Q, 0)], [balance(FRIEND, "free", 100), balance("own", "free", -100), limit_row(P, 1000)]
    has = lambda x: balance(BUYER, "free", x)
    begin = [at_book(P, "p0", [has(5000), balance("own", "free", -5000)], "wp"), at_book(P, "p1", base + [has(5000)]), at_book(Q, "n0", far[:2], "wn"), at_book(Q, "n1", far)]
    t0, t1, t2 = transit(Q, 0, BUYER, 700), transit(Q, 1, BUYER, 400), transit(Q, 2, BUYER, 300)
    sent = [at_book(P, "o1", base + [has(4300), balance(to, "held", 700), counters(Q, 1), t0], "t1", "n1")]
    sent_all = sent + [at_book(P, "o2", base + [has(3900), balance(to, "held", 1100), counters(Q, 2), t0, t1], "t2", "n1"), at_book(P, "o3", base + [has(3600), balance(to, "held", 1400), counters(Q, 3), t0, t1, t2], "t3", "n1")]
    got = [at_book(Q, "i1", far + [balance(MAKER, "free", 700), balance(of_p, "free", -700), counters(P, taken=1)], "t1", "o1")]
    decided = got + [at_book(Q, "r2", far + [balance(MAKER, "free", 700), balance(of_p, "free", -700), counters(P, taken=2, refused_now=1)], "t2", "o2"),
                     at_book(Q, "i3", far + [balance(MAKER, "free", 1000), balance(of_p, "free", -1000), counters(P, taken=3, refused_now=1)], "t3", "o3")]
    cases = []

    def add(what, rules, steps, note=None):
        cases.append(story(what, rules, begin + steps, note, books=[P, Q], rules="rules"))
    back2, done = back(5, at(10, 10), T2, o2, r2), settled(6, at(10, 11), o3, i3, 1000)
    whole = sent_all + decided + [at_book(P, back2, base + [has(4000), balance(to, "held", 1000), counters(Q, 3, 1), t0, t2], "r2", "o2")]
    closed = [at_book(P, done, base + [has(4000), balance(to, "free", 1000), counters(Q, 3, 1)], "i3")]
    add("accepted-refused-accepted", [27, 28, 29, 30, 49], whole + closed, "The second payment would exceed the limit of 1000. In the end p owes n 1000, and n has a claim of 1000 on p.")
    add("one-payment-closed", [29, 49], sent + got + [at_book(P, settled(3, at(10, 11), o1, i1, 700), base + [has(4300), balance(to, "free", 700), counters(Q, 1)], "i1")])
    early = lambda item: {**item, "recorded_at": at(9, 59, 59)}
    add("credited-before-it-was-sent", [29], sent + [at_book(Q, early(i1), WRONG, "t1", "o1"), at_book(Q, {**i1, "recorded_at": at(10)}, got[0]["expect"]["rows"], "t1", "o1")], "The clock of n is a second behind, so n waits.")
    add("refused-before-it-was-sent", [29], sent + [at_book(Q, early(refusal(2, at(10), T1, o1)), far + [counters(P, taken=1, refused_now=1)], "t1", "o1", doubt=True)], "A refusal moves no money, so its instant says nothing.")
    add("only-the-first-book-checks-the-signature", [10, 27], [at_book(P, "o1", refused("SIGNATURE_INVALID"), "t1", "n1", unproven=["t1"])] + sent + [at_book(Q, "i1", got[0]["expect"]["rows"], "t1", "o1", unproven=["t1"])],
        "n cannot verify the signature of the owner, for example because it does not know the newest keys. The certified entry of p is enough.")
    add("shown-twice", [29], sent + got + [at_book(Q, taken_in(3, at(10, 8), T1, o1), WRONG, "t1", "o1")])
    elsewhere = transfer(to_book=OTHER)
    sent_elsewhere = out(2, at(10), elsewhere, 0, n1)
    add("shown-to-another-book", [27, 29], [at_book(Q, taken_in(2, at(10, 5), elsewhere, sent_elsewhere), WRONG, elsewhere, sent_elsewhere)])
    add("one-is-missing-before", [29], sent_all + [at_book(Q, taken_in(2, at(10, 5), T2, o2, still=["0", "2"]), WRONG, "t2", "o2")])
    after_days = at(10, 1, 1, day=31)
    j2, j3, j1 = taken_in(2, after_days, T2, o2, still=["0", "2"]), taken_in(3, after_days, T3, o3, still=["0", "3"]), taken_in(4, at(12, day=31), T1, o1, still=["3"])
    credited = lambda x: [balance(MAKER, "free", x), balance(of_p, "free", -x)]
    held = lambda x, *open_rows: base + [has(3600), balance(to, "held", 1400 - x), counters(Q, 3)] + ([balance(to, "free", x)] if x else []) + list(open_rows)
    passed_over = [at_book(Q, {**j2, "recorded_at": at(10, 1, day=31)}, WRONG, "t2", "o2"), at_book(Q, j2, far + credited(400) + [counters(P, still=["0", "2"])], "t2", "o2"), at_book(Q, j3, far + credited(700) + [counters(P, still=["0", "3"])], "t3", "o3"),
                   at_book(P, settled(5, at(11, day=31), o3, j3, 700), held(700, t0), j3)]
    add("one-is-missing-for-30-days", [29, 49], sent_all + passed_over + [
        at_book(Q, {**j1, "from": {**j1["from"], "open": ["0", "3"]}}, WRONG, "t1", "o1"), at_book(Q, refusal(4, at(12, day=31), T1, o1, still=["3"]), far + credited(700) + [counters(P, taken=3, refused_now=1)], "t1", "o1"),
        at_book(Q, refusal(5, at(12, day=31), T1, o1, 2, still=["3"]), WRONG, "t1", "o1"), at_book(P, back(6, at(12, 1, day=31), T1, o1, refusal(4, at(12, day=31), T1, o1, still=["3"])), base + [has(4300), balance(to, "free", 700), counters(Q, 3, 1)], refusal(4, at(12, day=31), T1, o1, still=["3"]), "o1")],
        "The first payment is missing at n. After exactly 30 days the second one still waits, and one second later it is decided. The third one waits no longer. p closes the last two, and the first one stays in transit until n decides it, once.")
    add("closed-with-another-list", [49], sent_all + passed_over[:3] + [at_book(P, {**settled(5, at(11, day=31), o3, j3, 1400), "to": link(Q, 2, account=None, entry=digest(j3), open=["3"])}, WRONG, j3)], "The decision says that the first number is still open.")
    add("over-the-limit", [4, 28, 29], sent_all + got + [at_book(Q, taken_in(3, at(10, 6), T2, o2), FUNDS, "t2", "o2"), decided[1]])
    unknown = transfer(book=OTHER, to_book=P)
    sent_unknown = out(2, at(9), unknown, 0, p1, OTHER)
    add("never-had-a-limit", [29], [at_book(P, taken_in(2, at(10), unknown, sent_unknown, book=P), NOT_YOU, unknown, sent_unknown), at_book(P, refusal(2, at(10), unknown, sent_unknown, book=P), NOT_YOU, unknown, sent_unknown)])
    dollars = transfer(transfer_id="t6", amount={"asset_id": "fiat:USD", "exponent": 6, "amount": "5"})
    sent_dollars = out(2, at(10), dollars, 0, n1)
    add("asset-without-a-limit", [28, 29], [at_book(P, sent_dollars, WRONG, dollars, "n1"), at_book(Q, taken_in(2, at(10, 5), dollars, sent_dollars), FUNDS, dollars, sent_dollars),
                                            at_book(Q, refusal(2, at(10, 5), dollars, sent_dollars), far + [counters(P, taken=1, refused_now=1)], dollars, sent_dollars)],
        "n has given p a limit in euro only. An honest p does not send dollars. If they come, n decides them with refused.")
    add("name-of-the-transfer-ends-early", [41], [at_book(P, {**o1, "names": [{**o1["names"][0], "until": at(11)}]}, WRONG, "t1", "n1")])
    priced, dear = transfer(transfer_id="t7", fee="3"), {**allowed, "prices": [{**EUR, "amount": "3"}]}
    generous, dearer = transfer(transfer_id="t7", fee="10"), {**allowed, "prices": [{**EUR, "amount": "4"}]}
    cases.append(story("price-of-a-transfer", [27, 29, 52], begin + [
        at_book(P, out(2, at(10), priced, 0, n1), WRONG, priced, "n1"), at_book(P, out(2, at(10), priced, 0, n1, price=4), WRONG, priced, "n1"),
        at_book(P, out(2, at(10), priced, 0, n1, price=3), [balance("own", "free", -4997), limit_row(Q, 0), has(4297), balance(to, "held", 700), counters(Q, 1), t0], priced, "n1")], books=[P, Q], rules=dear))
    cases.append(story("price-above-the-fee", [27, 52], begin + [at_book(P, out(2, at(10), priced, 0, n1, price=p), TOO_LOW, priced, "n1") for p in (4, 3)], books=[P, Q], rules=dearer))
    cases.append(story("fee-above-the-price", [27, 52], begin + [
        at_book(P, out(2, at(10), generous, 0, n1, price=10), WRONG, generous, "n1"), at_book(P, out(2, at(10), generous, 0, n1, price=3), [balance("own", "free", -4997), limit_row(Q, 0), has(4297), balance(to, "held", 700), counters(Q, 1), t0], generous, "n1")],
        "The owner allows up to 10, and the book takes its price of 3.", books=[P, Q], rules=dear))
    everything = transfer(transfer_id="t8", amount={**EUR, "amount": "4998"}, fee="2")
    sent_everything = out(2, at(10), everything, 0, n1, price=2)
    refused_it = refusal(2, at(10, 5), everything, sent_everything)
    cases.append(story("returned-money-opens-the-account-again", [30, 52], begin[:2] + [
        at_book(P, sent_everything, [balance("own", "free", -4998), limit_row(Q, 0), balance(to, "held", 4998), counters(Q, 1), transit(Q, 0, BUYER, 4998)], everything, "n1"),
        at_book(P, back(3, at(10, 10), everything, sent_everything, refused_it), [balance("own", "free", -4998), limit_row(Q, 0), has(4998), counters(Q, 1, 1)], refused_it, sent_everything)],
        "The buyer sent everything, so its account ended. The smallest credit for a new account does not hold back what returns.", books=[P, Q], rules={**allowed, "opens_with": [{**EUR, "amount": "5000"}], "prices": [{**EUR, "amount": "2"}]}))
    cases.append(story("transfer-opens-no-account", [52], begin + sent, "The account of the other book is new here, but belongs to no identity.", books=[P, Q], rules={**allowed, "accounts_per_day": 0}))
    whatever = refusal(2, at(10, 5), T1, o1)
    refused_now = far + [counters(P, taken=1, refused_now=1)]
    add("refused-without-a-reason", [29], sent + [at_book(Q, whatever, NOT_YOU, "t1", "o1"), at_book(Q, whatever, refused_now, "t1", "o1", doubt=True)], "The limit covers the payment. Only a member that has a reason of its own, such as a contradiction of p, accepts the refusal.")
    tiny = transfer(transfer_id="t9", amount={**EUR, "amount": "99"})
    sent_tiny = out(2, at(10), tiny, 0, n1)
    cases.append(story("refused-because-it-opens-no-account", [29, 52], begin + [at_book(Q, taken_in(2, at(10, 5), tiny, sent_tiny), WRONG, tiny, sent_tiny), at_book(Q, refusal(2, at(10, 5), tiny, sent_tiny), refused_now, tiny, sent_tiny)],
                       books=[P, Q], rules={**allowed, "opens_with": [{**EUR, "amount": "100"}]}))
    add("certificate-is-missing", [29], sent + [at_book(Q, "i1", MISSING, "t1")])
    add("another-recipient", [29], sent + [at_book(Q, {**i1, "postings": postings((FRIEND, "free", 700), (of_p, "free", -700))}, WRONG, "t1", "o1")])
    add("another-amount", [29], sent + [at_book(Q, {**i1, "postings": postings((MAKER, "free", 699), (of_p, "free", -699))}, WRONG, "t1", "o1")])
    big, late = transfer(amount={**EUR, "amount": "5001"}), out(2, at(12), T1, 0, n1)
    add("more-than-the-owner-has", [4, 27], [at_book(P, out(2, at(10), big, 0, n1), FUNDS, big, "n1")])
    add("transfer-has-ended", [27], [at_book(P, late, NOT_NOW, "t1", "n1")])
    second_time = out(3, at(10, 1), T1, 1, n1)
    add("transfer-entered-twice", [27, 41], sent + [at_book(P, second_time, NOT_NOW, "t1", "n1"), at_book(P, {**second_time, "names": [{**second_time["names"][0], "last": "2"}]}, WRONG, "t1", "n1")], "With its last place the name would say that the same matter goes on. Then one order would send the money twice.")
    counted = lambda when: called(N(["wwap.transfer", BUYER, "t1"]), None, max(when, T1["expires_at"]))
    not_sent = lambda position, when, **k: entry(position, "post", when, P, **{**dict(records=[digest(T1)], names=[counted(when)], by=BUYER), **k})
    unchanged = base + [has(5000)]
    add("transfer-that-came-too-late", [27, 41], [at_book(P, not_sent(2, at(11, 59, 59)), WRONG, "t1"), at_book(P, not_sent(2, at(12, 5), by=None), WRONG, "t1"), at_book(P, not_sent(2, at(12, 5), postings=postings((BUYER, "free", -700), ("own", "free", 700))), WRONG, "t1"),
                                                  at_book(P, not_sent(2, at(12, 5)), unchanged, "t1"), at_book(P, not_sent(3, at(12, 6)), NOT_NOW, "t1")], "The certificate of this entry shows the owner that nothing was sent.")
    add("sent-transfer-called-too-late", [27, 41], sent + [at_book(P, not_sent(3, at(12, 5)), NOT_NOW, "t1")], "The name has left the state at 12:00, but entry 2 has it.")
    add("limit-not-shown", [28], [at_book(P, "o1", MISSING, "t1")])
    add("limit-of-another-book", [28], [at_book(P, out(2, at(10), T1, 0, p1), WRONG, "t1", "p1")])
    third = {**n1, "book": OTHER}
    add("limit-that-a-third-book-gave", [28], [at_book(P, out(2, at(10), T1, 0, third), WRONG, "t1", third)])
    add("transfer-not-named", [27, 29], [at_book(P, {**o1, "records": [digest(n1)]}, NOT_YOU, "t1", "n1")], "Nothing in records is signed by the owner.")
    cents = {**EUR, "exponent": 2}
    add("another-asset", [29], sent + [at_book(Q, {**i1, "postings": sorted([money(MAKER, "free", 700, cents), money(of_p, "free", -700, cents)], key=lambda p: p["account"])}, WRONG, "t1", "o1")])
    scaled = {**o1, "postings": [{**p, **cents} for p in o1["postings"]]}
    add("sent-with-another-exponent", [29], [at_book(Q, taken_in(2, at(10, 5), T1, scaled), WRONG, "t1", scaled)] + got,
        "Both amounts read 700, one with exponent 6 and one with exponent 2. They are different amounts.")
    wrong_owner = {**o1, "to": {**o1["to"], "account": FRIEND}}
    add("sent-with-another-owner", [27, 29], [at_book(Q, refusal(2, at(10, 5), T1, wrong_owner), WRONG, "t1", wrong_owner, doubt=True)] + got,
        "Even a refusal has to be about the transfer of this owner.")
    detour = transfer(via=[OTHER])
    direct = out(2, at(10), detour, 0, n1)
    add("sent-past-a-clearing-book", [27, 29, 50], [at_book(Q, taken_in(2, at(10, 5), detour, direct), WRONG, detour, direct)] + got,
        "The first book sent the payment directly to the last. The owner chose another way.")
    add("goes-to-another-book", [27, 29], [at_book(P, {**o1, "to": {**o1["to"], "book": OTHER}, "postings": postings((BUYER, "free", -700), ("book:" + OTHER, "held", 700))}, WRONG, "t1", "n1")])
    add("closed-with-the-decision-about-an-earlier-one", [49], sent_all + got + [at_book(P, {**settled(5, at(10, 11), o3, i1, 1400)}, WRONG, "i1")], "The other two payments are not decided yet.")
    foreign, elsewhere_sent = {**r2, "book": OTHER}, {**o2, "book": OTHER}
    add("decision-of-another-book", [30], sent_all + decided + [at_book(P, back(5, at(10, 10), T2, o2, foreign), WRONG, foreign, "o2")])
    add("decision-about-another-payment", [30], sent_all + decided + [at_book(P, back(5, at(10, 10), T1, o1, r2), WRONG, "r2", "o1", "o2")])
    for what, theirs in (("payment", o1), ("book", elsewhere_sent)):
        odd = {**r2, "from": {**r2["from"], "entry": digest(theirs)}}
        add("refusal-names-another-" + what, [30], sent_all + decided + [at_book(P, back(5, at(10, 10), T2, o2, odd), WRONG, odd, theirs)])
    add("decision-that-is-no-entry", [30], sent_all + decided + [at_book(P, back(5, at(10, 10), T2, o2, T2), WRONG, "t2", "o2")])
    add("wrong-number", [29], [at_book(P, out(2, at(10), T1, 1, n1), WRONG, "t1", "n1")])
    from_p = paid_in("outside:bank/wire 5", of_p, 1000, Q)
    got_money = entry(5, "post", at(14), Q, records=[digest(from_p)], names=[called(from_p["name"])], postings=postings((of_p, "free", 1000), ("own", "free", -1000)))
    pays = entry(7, "post", at(14, 5), P, records=[digest(got_money)], names=[called(digest(got_money))], postings=postings((to, "free", -1000), ("own", "free", 1000)))
    received = [balance(FRIEND, "free", 100), balance(MAKER, "free", 1000), balance("own", "free", -1100), limit_row(P, 1000), counters(P, taken=3, refused_now=1)]
    less = {**got_money, "postings": postings((of_p, "free", 999), ("own", "free", -999))}
    add("debt-is-paid-from-outside", [5, 28], whole + closed + [
        at_book(P, {**pays, "records": [], "names": []}, NOT_YOU), at_book(Q, got_money, received, from_p), at_book(P, pays, MISSING), at_book(P, {**pays, "records": [digest(less)], "names": [called(digest(less))]}, WRONG, less),
        at_book(P, {**pays, "names": []}, WRONG, got_money), at_book(P, {**pays, "names": [called(digest(got_money), None, at(15))]}, WRONG, got_money), at_book(P, pays, [balance("own", "free", -4000), limit_row(Q, 0), has(4000), counters(Q, 3, 1)], got_money)],
        "p owes n 1000 and pays them from outside. The certified entry of n is what allows p to lower the debt.")
    wire = paid_in("outside:bank/wire 4", of_p, 500, Q)
    got_part = entry(5, "post", at(14), Q, records=[digest(wire)], names=[called(wire["name"])], postings=postings((of_p, "free", 500), ("own", "free", -500)))
    part = lambda position, last: entry(position, "post", at(14, position), P, records=[digest(got_part)], names=[called(digest(got_part), last)], postings=postings((to, "free", -500), ("own", "free", 500)))
    add("debt-lowered-twice-for-one-payment", [28, 41], whole + closed + [at_book(P, part(7, None), [balance(to, "free", 500), balance("own", "free", -4500), limit_row(Q, 0), has(4000), counters(Q, 3, 1)], got_part), at_book(P, part(8, "7"), WRONG, got_part), at_book(P, part(8, None), NOT_NOW, got_part)],
        "p paid 500 of its debt of 1000 and cannot count them twice.")
    ends, half = entry(5, "limit", at(13), Q, limits=[{"book": P, **EUR, "amount": "0"}]), paid_in("outside:bank/wire 6", of_p, 500, Q)
    got_half = entry(6, "post", at(14), Q, records=[digest(half)], names=[called(half["name"])], postings=postings((of_p, "free", 500), ("own", "free", -500)))
    people, counted = [balance(FRIEND, "free", 100), balance(MAKER, "free", 1000)], [limit_row(P, 0), counters(P, taken=3, refused_now=1)]
    add("debt-above-a-lower-limit", [4, 28], whole + [at_book(Q, ends, people + counted + [balance(of_p, "free", -1000), balance("own", "free", -100)]), at_book(Q, got_half, people + counted + [balance(of_p, "free", -500), balance("own", "free", -600)], half)],
        "p owes more than the new limit allows. An entry that lowers the debt is not refused for that.")
    add("earlier-one-closed-while-others-wait", [49], sent_all + got + [at_book(P, settled(5, at(10, 11), o1, i1, 700), base + [has(3600), balance(to, "held", 700), balance(to, "free", 700), counters(Q, 3), t1, t2], "i1")],
        "The decision about the first payment says nothing about the two after it.")
    add("money-returns-without-a-decision", [30], sent + [at_book(P, back(3, at(10, 10), T1, o1, r2), MISSING, "o1")])
    add("money-returns-after-it-was-accepted", [30], sent + got + [at_book(P, back(3, at(10, 10), T1, o1, i1), NOT_YOU, "i1", "o1")])
    add("money-returns-twice", [30], whole + [at_book(P, {**back2, "position": "6"}, WRONG, "r2", "o2")])
    add("money-returns-to-somebody-else", [30], sent_all + decided + [at_book(P, {**back2, "to": {**back2["to"], "account": FRIEND}, "postings": postings((to, "held", -400), (FRIEND, "free", 400))}, WRONG, "r2", "o2")])
    add("closed-before-the-refusal-came-back", [49], sent_all + decided + [at_book(P, settled(5, at(10, 11), o3, i3, 1400), WRONG, "i3")], "The decision says that one payment was refused, and p has returned none.")
    # The hardest case: the bank takes the money back while it is on its way to n, or after it arrived there
    end = at(9, day=20)
    shows = lambda rows, *numbers: {"rows": sorted(rows, key=canonical), "outside": [{**EUR, "reversible": str(a), "missing": str(b)} for a, b in numbers]}
    bank = paid_in("outside:bank/1/17", BUYER, 2000, P, until=end)
    comes = outside_step(0, at(8), [bank], [(bank["name"], None)], [("reversible", "free", -2000), (BUYER, "free", 2000)], P)
    risk, gone = (lambda x: balance("reversible", "free", -x)), (lambda x: balance("missing", "free", -x))
    paper = paid_out("outside:bank/1/18", bank, 2000)
    returns = lambda position: outside_step(position, at(12), [paper, bank], [(paper["name"], None), (bank["name"], "0")], [("reversible", "free", 2000), (BUYER, "free", -1300), ("missing", "free", -700)], P)
    from_n = lambda position: outside_step(position, at(12), [paper, bank], [(paper["name"], None), (bank["name"], "0")], [("reversible", "free", 2000), (BUYER, "free", -1300), (to, "free", -700)], P)
    lent = [at_book(P, comes, shows([has(2000), risk(2000)], (2000, 0)), bank, also="outside"), at_book(P, "p1", [has(2000), risk(2000), limit_row(Q, 0)]), *begin[2:],
            at_book(P, "o1", [has(1300), risk(2000), limit_row(Q, 0), balance(to, "held", 700), counters(Q, 1), t0], "t1", "n1")]
    arrived = [balance(MAKER, "free", 700), balance(of_p, "free", -700), counters(P, taken=1)]
    alone = lambda what, rules, steps, note: cases.append(story(what, rules, steps, note, books=[P, Q], rules="rules"))
    pays_on = entry(3, "post", at(13), Q, records=[digest(EVENT)], names=[called(N(["wwap.event", MAKER, "delivered-7"]))], by=MAKER, postings=postings((MAKER, "free", -700), (FRIEND, "free", 700)))
    spent_there = at_book(Q, pays_on, [balance(FRIEND, "free", 800), balance("own", "free", -100), limit_row(P, 1000), balance(of_p, "free", -700), counters(P, taken=1)], EVENT)
    alone("taken-back-after-the-money-reached-another-book", [28, 55, 56], lent + got + [
        at_book(P, settled(3, at(10, 11), o1, i1, 700), [has(1300), risk(2000), limit_row(Q, 0), balance(to, "free", 700), counters(Q, 1)], "i1"), at_book(P, from_n(4), WRONG, paper, bank),
        at_book(P, returns(4), shows([gone(700), limit_row(Q, 0), balance(to, "free", 700), counters(Q, 1)], (0, 700)), paper, bank, also="outside"), spent_there],
        "p still owes n 700, although the bank took back what p had for it. The payee at n keeps the money and can spend it. n loses nothing by this, and would lose at most its limit if p never paid. p cannot make n pay.")
    alone("taken-back-while-the-money-is-on-its-way", [30, 55, 56], lent + [at_book(P, returns(3), shows([gone(700), limit_row(Q, 0), balance(to, "held", 700), counters(Q, 1), t0], (0, 700)), paper, bank, also="outside"), *got,
        at_book(P, settled(4, at(12, 11), o1, i1, 700), shows([gone(700), limit_row(Q, 0), balance(to, "free", 700), counters(Q, 1)], (0, 700)), "i1", also="outside"), spent_there],
        "The transfer goes on. The end is the same as when the return came later.")
    refuses = refusal(2, at(12, 5), T1, o1)
    returned = [at_book(P, returns(3), shows([gone(700), limit_row(Q, 0), balance(to, "held", 700), counters(Q, 1), t0], (0, 700)), paper, bank, also="outside"), at_book(Q, refuses, far + [counters(P, taken=1, refused_now=1)], "t1", "o1", doubt=True),
                at_book(P, back(4, at(12, 10), T1, o1, refuses), shows([has(700), gone(700), limit_row(Q, 0), counters(Q, 1, 1)], (0, 700)), refuses, "o1", also="outside")]
    alone("taken-back-and-then-refused-by-the-other-book", [30, 55], lent + returned + [at_book(P, outside_step(5, at(12, 11), [bank], [(bank["name"], "3")], [(BUYER, "free", -700), ("missing", "free", 700)], P), shows([limit_row(Q, 0), counters(Q, 1, 1)]), bank, also="outside")],
        "The money comes back to the owner, who owes it to the record keeper of p.")
    # The payment of a debt between two books
    may_return = paid_in("outside:bank/wire 5", of_p, 1000, Q, until=end)
    takes = lambda how, part="free", when=at(14): outside_step(6, when, [may_return], [(may_return["name"], None)], [(how, part, -1000), (of_p, part, 1000)], Q)
    settled_at_last = takes("own", when=at(9, day=20))
    pays_debt = entry(7, "post", at(9, 5, day=20), P, records=[digest(settled_at_last)], names=[called(digest(settled_at_last))], postings=postings((to, "free", -1000), ("own", "free", 1000)))
    wire_back = paid_out("outside:bank/wire 6", may_return, 1000)
    at_n = [*people, *counted]
    wire_returns = lambda *moves: outside_step(7, at(9, day=25), [wire_back, may_return], [(wire_back["name"], None), (may_return["name"], "6")], [("own", "free", 1000), *moves], Q)
    add("payment-of-a-debt-is-taken-back", [28, 54, 55, 56], whole + closed + [
        at_book(Q, ends, shows(at_n + [balance("own", "free", -100), balance(of_p, "free", -1000)]), also="outside"), at_book(Q, takes("reversible", "held"), NOT_YOU, may_return), at_book(Q, takes("reversible"), NOT_YOU, may_return), at_book(Q, takes("own"), NOT_YOU, may_return),
        at_book(Q, settled_at_last, shows(at_n + [balance("own", "free", -1100)]), may_return, also="outside"), at_book(P, pays_debt, base[1:] + [balance("own", "free", -4000), has(4000), counters(Q, 3, 1)], settled_at_last),
        at_book(Q, wire_returns((of_p, "free", -1000)), WRONG, wire_back, may_return), at_book(Q, wire_returns(("missing", "free", -1000)), shows(at_n + [balance("own", "free", -100), gone(1000)], (0, 1000)), wire_back, may_return, also="outside")],
        "Only money that is final pays a debt between books. The date was wrong, and the record keeper of n, whose witness signed it, carries the loss. p has paid.")
    # How long one book may owe another
    a_day = {**allowed, "owed_for_seconds": 86400}
    small = transfer(transfer_id="t2", amount={**EUR, "amount": "200"}, expires_at=at(12, day=4))
    sent_small = out(3, at(10, day=2), small, 1, n1)
    in_time, too_late = taken_in(3, at(10, 4, 59, day=2), small, sent_small), taken_in(3, at(10, 5, day=2), small, sent_small)
    owes = lambda x, *more: far + [balance(MAKER, "free", 900), balance(of_p, "free", -x), counters(P, taken=2), *more]
    line = begin + sent + got + [at_book(P, sent_small, base + [has(4100), balance(to, "held", 900), counters(Q, 2), t0, transit(Q, 1, BUYER, 200)], small, "n1")]
    cases.append(story("debt-is-not-a-day-old", [57], line + [at_book(Q, in_time, owes(900), small, sent_small)], "p has owed 700 since 10:05 of the day before. One second is left.", books=[P, Q], rules=a_day))
    wire = paid_in("outside:bank/wire 8", of_p, 700, Q)
    settles = lambda position, amount=700, record=wire, when=at(11, day=2): outside_step(position, when, [record], [(record["name"], None)], [("own", "free", -amount), (of_p, "free", amount)], Q)
    part = paid_in("outside:bank/wire 8", of_p, 699, Q)
    after_pay = lambda x: [balance(FRIEND, "free", 100), balance("own", "free", -100 - x), limit_row(P, 1000), balance(MAKER, "free", 700), counters(P, taken=1)] + ([balance(of_p, "free", x - 700)] if x < 700 else [])
    then = lambda position, when: {**too_late, "position": str(position), "recorded_at": when}
    cases.append(story("debt-is-a-day-old", [57], line + [at_book(Q, too_late, FUNDS, small, sent_small), at_book(Q, refusal(3, at(10, 5, day=2), small, sent_small), far + [balance(MAKER, "free", 700), balance(of_p, "free", -700), counters(P, taken=2, refused_now=1)], small, sent_small)],
                       "The limit of 1000 would cover the payment, but p has owed for too long. n can refuse it, and the money returns.", books=[P, Q], rules=a_day))
    cases.append(story("old-debt-is-paid", [57], line + [at_book(Q, settles(3, 699, part), after_pay(699), part), at_book(Q, then(4, at(11, 1, day=2)), FUNDS, small, sent_small)], "One unit of the old debt is still open.", books=[P, Q], rules=a_day))
    cases.append(story("old-debt-is-paid-in-full", [57], line + [at_book(Q, settles(3), after_pay(700), wire), at_book(Q, then(4, at(11, 1, day=2)), [balance(FRIEND, "free", 100), balance("own", "free", -800), limit_row(P, 1000), balance(MAKER, "free", 900), balance(of_p, "free", -200), counters(P, taken=2)], small, sent_small)],
                       "The debt of 200 is new and has a day of its own.", books=[P, Q], rules=a_day))
    undone = paid_out("outside:bank/wire 9", wire, 700)
    after_loss = [balance(FRIEND, "free", 100), balance("own", "free", -100), balance("missing", "free", -700), limit_row(P, 1000)]
    cases.append(story("old-debt-whose-payment-was-taken-back", [55, 57], line + [at_book(Q, settles(3), after_pay(700), wire),
                       at_book(Q, outside_step(4, at(11, 1, day=2), [undone, wire], [(undone["name"], None), (wire["name"], "3")], [("own", "free", 700), ("missing", "free", -700)], Q), after_loss + [balance(MAKER, "free", 700), counters(P, taken=1)], undone, wire),
                       at_book(Q, then(5, at(11, 2, day=2)), after_loss + [balance(MAKER, "free", 900), balance(of_p, "free", -200), counters(P, taken=2)], small, sent_small)],
                       "The debt was paid with money that was final. What a bank does later changes nothing between the books.", books=[P, Q], rules=a_day))
    # One payment outside, stated for two books
    twice = paid_in("outside:bank/1/16", BUYER, 5000, P)
    here, there = outside_step(0, at(8), [twice], [(twice["name"], None)], [("own", "free", -5000), (BUYER, "free", 5000)], P), {**twice, "book": Q}
    at_q = outside_step(0, at(8), [there], [(there["name"], None)], [("own", "free", -5000), (BUYER, "free", 5000)], Q)
    credited = [balance(BUYER, "free", 5000), balance("own", "free", -5000)]
    add_two = lambda what, note, steps, own_rules: cases.append(story(what, [53], [at_book(P, here, credited, twice), *steps], note, books=[P, Q], rules=own_rules))
    add_two("one-payment-stated-for-two-books", "The witness saw 5000 once. n holds both statements and refuses.", [at_book(Q, at_q, NOT_YOU, there, twice)], RULES)
    other_witness = {**there, "issuer": STRANGER, "name": "outside:BANK/1/16"}
    add_two("one-payment-stated-for-two-books-by-two-witnesses", "This is not prevented. The two books list one account outside under two names, each with a witness of its own, and 5000 become 10000. Only a comparison of the two books shows it.",
            [at_book(Q, {**at_q, "records": [digest(other_witness)], "names": [called(other_witness["name"])]}, credited, other_witness, twice)], {**RULES, "witnesses": [{"account": "BANK", "identity": STRANGER}, *RULES["witnesses"]]})
    lie = refusal(5, at(10, 20), T1, o1, 2)
    add("false-refusal-after-the-end", [30, 49], whole + closed + [at_book(P, back(7, at(10, 21), T1, o1, lie), WRONG, lie, "o1")], "A dishonest n states later that it refused the first payment. p has no such payment in transit any more.")
    write("transfers", "Payments between two books in every ending. " + ENTER_AT, cases, records)


def clearing():
    wp, p0, p1 = opening(P, BUYER, 5000, [(CLEAR, 0)])
    wn, n0, n1 = opening(Q, FRIEND, 100, [(CLEAR, 1000)])
    from_p = paid_in("outside:bank/from p", "book:" + P, 1500, CLEAR)
    paid = entry(0, "post", at(8), CLEAR, records=[digest(from_p)], names=[called("outside:bank/from p")], postings=postings(("book:" + P, "free", 1500), ("own", "free", -1500)))
    c1 = entry(1, "limit", at(8), CLEAR, limits=sorted([{"book": P, **EUR, "amount": "0"}, {"book": Q, **EUR, "amount": "0"}], key=lambda x: x["book"]))
    T1, T2 = transfer(via=[CLEAR]), transfer(via=[CLEAR], transfer_id="t2", amount={**EUR, "amount": "600"})
    o1, o2 = out(2, at(10), T1, 0, c1, to=CLEAR), out(3, at(10, 1), T2, 1, c1, to=CLEAR)

    def through(position, when, record, sent, sequence):
        amount = int(record["amount"]["amount"])
        return entry(position, "pass", when, CLEAR, records=sorted([digest(record), digest(n1)]), **came(sent, 0), to=link(Q, sequence, account=record["issuer"], entry=None, open=None),
                     postings=postings(("book:" + P, "free", -amount), ("book:" + Q, "held", amount)))
    s1, s2 = through(2, at(10, 2), T1, o1, 0), through(3, at(10, 3), T2, o2, 1)
    i1, r2 = taken_in(2, at(10, 5), T1, s1), refusal(3, at(10, 6), T2, s2)
    records = {"rules": {**RULES, "limits": most(1000, CLEAR)}, "wp": wp, "wn": wn, "wc": from_p, "p0": p0, "p1": p1, "n0": n0, "n1": n1, "c0": paid, "c1": c1, "t1": T1, "t2": T2, "o1": o1, "o2": o2, "s1": s1, "s2": s2, "i1": i1, "r2": r2}
    to, of_p, of_clear = "book:" + Q, "book:" + P, "book:" + CLEAR
    base = [balance("own", "free", -5000), limit_row(CLEAR, 0)]
    far = [balance(FRIEND, "free", 100), balance("own", "free", -100), limit_row(CLEAR, 1000)]
    mid = [balance("own", "free", -1500), limit_row(P, 0), limit_row(Q, 0)]
    has = lambda x: balance(BUYER, "free", x)
    begin = [at_book(P, "p0", [has(5000), balance("own", "free", -5000)], "wp"), at_book(P, "p1", base + [has(5000)]), at_book(Q, "n0", far[:2], "wn"), at_book(Q, "n1", far),
             at_book(CLEAR, "c0", [balance("own", "free", -1500), balance(of_p, "free", 1500)], "wc"), at_book(CLEAR, "c1", mid + [balance(of_p, "free", 1500)]),
             at_book(P, "o1", base + [has(4300), balance(of_clear, "held", 700), counters(CLEAR, 1), transit(CLEAR, 0, BUYER, 700)], "t1", "c1")]
    one = [at_book(CLEAR, "s1", mid + [balance(of_p, "free", 800), balance(to, "held", 700), counters(P, taken=1), counters(Q, 1), transit(Q, 0, BUYER, 700)], "t1", "o1", "n1")]
    both = [at_book(P, "o2", base + [has(3700), balance(of_clear, "held", 1300), counters(CLEAR, 2), transit(CLEAR, 0, BUYER, 700), transit(CLEAR, 1, BUYER, 600)], "t2", "c1")] + one + [
        at_book(CLEAR, "s2", mid + [balance(of_p, "free", 200), balance(to, "held", 1300), counters(P, taken=2), counters(Q, 2), transit(Q, 0, BUYER, 700), transit(Q, 1, BUYER, 600)], "t2", "o2", "n1")]
    credited = far + [balance(MAKER, "free", 700), balance(of_clear, "free", -700)]
    credit, refuse = at_book(Q, "i1", credited + [counters(CLEAR, taken=1)], "t1", "s1"), at_book(Q, "r2", credited + [counters(CLEAR, taken=2, refused_now=1)], "t2", "s2")
    cases = []

    def add(what, rules, steps, note=None):
        cases.append(story(what, rules, begin + steps, note, books=[P, Q, CLEAR], rules="rules"))
    add("through-a-clearing-book", [50], one + [credit, at_book(CLEAR, settled(3, at(10, 9), s1, i1, 700), mid + [balance(of_p, "free", 800), balance(to, "free", 700), counters(P, taken=1), counters(Q, 1)], "i1"),
                                                at_book(P, settled(3, at(10, 9), o1, s1, 700), base + [has(4300), balance(of_clear, "free", 700), counters(CLEAR, 1)], "s1")],
        "p paid 1500 in, and 700 of it is used. p and n have no limit for each other.")
    returned = back(4, at(10, 10), T2, s2, r2)
    again = transfer(transfer_id="t3", book=CLEAR, amount={**EUR, "amount": "250"})
    add("refused-behind-the-clearing-book", [30, 50], both + [
        credit, refuse, at_book(CLEAR, returned, mid + [balance(of_p, "free", 200), has(600), balance(to, "held", 700), counters(P, taken=2), counters(Q, 2, 1), transit(Q, 0, BUYER, 700)], "r2", "s2"),
        at_book(CLEAR, out(5, at(10, 11), again, 2, n1, CLEAR), mid + [balance(of_p, "free", 200), has(350), balance(to, "held", 950), counters(P, taken=2), counters(Q, 3, 1), transit(Q, 0, BUYER, 700), transit(Q, 2, BUYER, 250)], again, "n1")],
        "The money stays at the clearing book in the account of the payer, who sends a part of it again.")
    big = transfer(via=[CLEAR], transfer_id="t4", amount={**EUR, "amount": "1501"})
    big_out = out(3, at(10, 1), big, 1, c1, to=CLEAR)
    add("more-than-was-paid-in", [4, 50], one + [at_book(CLEAR, through(3, at(10, 3), big, big_out, 1), FUNDS, big, big_out, "n1")], "A dishonest p sends more than it paid in. Its own entries say otherwise, and that does not help it.")
    pays_in = entry(3, "post", at(9), P, records=[digest(paid)], names=[called(digest(paid))], postings=postings((of_clear, "free", -1500), ("own", "free", 1500)))
    gives = lambda amount: entry(2, "limit", at(8, 30), P, limits=most(amount, CLEAR))
    given = lambda amount: [has(5000), balance("own", "free", -5000), limit_row(CLEAR, amount)]
    enters = lambda expect, position="3": at_book(P, {**pays_in, "position": position}, expect, paid)
    before = begin[:6]
    cases.append(story("pays-in-with-a-limit-for-the-clearing-book", [4, 28, 50], before + [enters(FUNDS, "2"), at_book(P, gives(1499), given(1499)), enters(FUNDS), at_book(P, {**gives(1500), "position": "3"}, given(1500)), enters([has(5000), balance("own", "free", -3500), balance(of_clear, "free", -1500), limit_row(CLEAR, 1500)], "4")],
                       "What p paid in is money that the clearing book owes it. So p gives a limit for it first.", books=[P, Q, CLEAR], rules={**records["rules"], "limits": most(1500, CLEAR)}))
    add("passed-on-before-it-was-sent", [29, 50], [at_book(CLEAR, {**s1, "recorded_at": at(9, 59, 59)}, WRONG, "t1", "o1", "n1")] + one)
    add("passes-on-less", [50], [at_book(CLEAR, {**s1, "postings": postings((of_p, "free", -699), (to, "held", 699))}, WRONG, "t1", "o1", "n1")])
    add("names-another-owner", [30, 50], [at_book(CLEAR, {**s1, "to": {**s1["to"], "account": FRIEND}}, WRONG, "t1", "o1", "n1")], "A refused payment would return to somebody else.")
    started = out(2, at(10, 2), T1, 0, n1, CLEAR)
    add("sent-from-the-middle", [27, 29, 50], [at_book(Q, taken_in(2, at(10, 5), T1, started), WRONG, "t1", started), credit],
        "This book was to pass the payment on. An order that starts there would need a different transfer.")
    skip = transfer(via=[CLEAR, name("second clearing book")])
    skip_out = out(2, at(10), skip, 0, c1, to=CLEAR)
    add("a-book-on-the-way-left-out", [50], [at_book(CLEAR, through(2, at(10, 2), skip, skip_out, 0), WRONG, skip, skip_out, "n1")])
    add("credited-at-the-clearing-book", [50], [at_book(CLEAR, taken_in(2, at(10, 2), T1, o1, book=CLEAR), WRONG, "t1", "o1")], "The transfer says that the money goes on.")
    stopped = refusal(2, at(10, 2), T1, o1, book=CLEAR)
    not_passed = mid + [balance(of_p, "free", 1500), counters(P, taken=1, refused_now=1)]
    add("next-book-gave-no-limit", [28, 29, 50], [at_book(CLEAR, "s1", MISSING, "t1", "o1"), at_book(CLEAR, stopped, NOT_YOU, "t1", "o1", "n1"), at_book(CLEAR, stopped, not_passed, "t1", "o1")], "A member that knows the limit of the next book does not accept that the clearing book refuses.")
    small = {**n1, "position": "2", "limits": [{**n1["limits"][0], "amount": "699"}]}
    add("limit-of-the-next-book-is-too-low", [29, 50], [at_book(CLEAR, stopped, not_passed, "t1", "o1", "n1", small)], "The newest limit counts.")
    huge = transfer(via=[CLEAR], transfer_id="t5", amount={**EUR, "amount": "1001"})
    invented = through(3, at(10, 3), huge, out(3, at(10, 1), huge, 1, c1, to=CLEAR), 0)
    add("dishonest-clearing-book", [28, 50], [at_book(Q, taken_in(2, at(10, 5), huge, invented), FUNDS, huge, invented)], "The clearing book signs a payment without money behind it. n loses at most its limit of 1000.")
    shows = lambda rows, *numbers: {"rows": sorted(rows, key=canonical), "outside": [{**EUR, "reversible": str(a), "missing": str(b)} for a, b in numbers]}
    paper = paid_out("outside:bank/back to p", from_p, 1500)
    takes_back = outside_step(3, at(12), [paper, from_p], [(paper["name"], None), (from_p["name"], "0")], [("own", "free", 1500), ("missing", "free", -1500)], CLEAR)
    middle, passed = [balance("missing", "free", -1500), limit_row(P, 0), limit_row(Q, 0)], through(5, at(12, 10), T2, o2, 1)
    way = one + [credit, at_book(CLEAR, takes_back, shows(middle + [balance(of_p, "free", 800), balance(to, "held", 700), counters(P, taken=1), counters(Q, 1), transit(Q, 0, BUYER, 700)], (0, 1500)), paper, from_p, also="outside"),
                 at_book(CLEAR, settled(4, at(12, 9), s1, i1, 700), shows(middle + [balance(of_p, "free", 800), balance(to, "free", 700), counters(P, taken=1), counters(Q, 1)], (0, 1500)), "i1", also="outside"), both[0],
                 at_book(CLEAR, passed, shows(middle + [balance(of_p, "free", 200), balance(to, "free", 700), balance(to, "held", 600), counters(P, taken=2), counters(Q, 2), transit(Q, 1, BUYER, 600)], (0, 1500)), "t2", "o2", "n1", also="outside")]
    add("taken-back-behind-a-clearing-book", [50, 55, 56], way, "The bank takes back what p paid in, after it was final and 700 of it reached n. The record keeper of the clearing book carries the loss, and everybody sees it. p keeps what it paid for, and nothing changes at n.")
    write("clearing", "Payments that pass a clearing book. " + ENTER_AT, cases, records)


def older_ledgers():
    old = "old:account-0042"
    first = lambda book: entry(0, "carry", at(9), book, names=[called("outside:bank/block 9 invoice 5")], postings=postings((BUYER, "free", 300), (old, "free", 200), ("own", "free", -500)))
    second = lambda book, position=1, when=at(9, 1): entry(position, "carry", when, book, names=[called(SCOPE)], postings=postings((MAKER, "held", 40), ("own", "free", -40)))
    extra = lambda book, position, when: entry(position, "post", when, book, records=[name("paid in")], names=[called("outside:bank/x")], postings=postings((BUYER, "free", 1), ("own", "free", -1)))
    final = lambda position: [balance(BUYER, "free", 300), balance(old, "free", 200), balance(MAKER, "held", 40), balance("own", "free", -540), name_row("outside:bank/block 9 invoice 5", 0), name_row(SCOPE, position)]
    half = [balance(BUYER, "free", 300), balance(old, "free", 200), balance("own", "free", -500), name_row("outside:bank/block 9 invoice 5", 0)]
    timeless = [{**r, "position": "0"} if r["row"] == "name" else r for r in final(1)]
    record = book_record(carried={"last": "shop ledger, block 9", "state": state(timeless), "keeper": KEEPER}, nonce="book-3")
    book = digest(record)
    c0, c1 = first(book), second(book)
    one, two, cases = enter("c0", after([c0], half)), enter("c1", after([c0, c1], final(1))), []

    def add(what, steps, note=None):
        cases.append(story(what, [48], steps, note, book_record="book"))
    proof = name("proof under the older rules")
    claim = entry(2, "post", at(10), book, records=[proof], names=[called(proof)], by=FRIEND, postings=postings((FRIEND, "free", 200), (old, "free", -200)))
    add("taken-over-and-claimed", [one, two, enter(claim, after([c0, c1, claim], [r for r in final(1) if r.get("account") != old] + [balance(FRIEND, "free", 200), name_row(proof, 2)], True), also="rows")],
        "The owner of account-0042 shows an identity later and gets the money.")
    add("payment-before-the-end", [one, enter(extra(book, 1, at(9, 1)), WRONG), two])
    add("carry-after-the-end", [one, two, enter(entry(2, "carry", at(9, 2), book, postings=postings((BUYER, "free", 1), ("own", "free", -1))), WRONG)])
    add("older-account-gets-money", [one, two, enter({**extra(book, 2, at(10)), "postings": postings((old, "free", 1), ("own", "free", -1))}, WRONG)])
    add("claim-without-proof", [one, two, enter({**claim, "records": []}, NOT_YOU)])
    d1, d2, d3 = entry(1, "turn", at(9, 30), book, records=[name("turn")], since=at(9, 1), names=[called("pause")]), second(book, 2, at(9, 31)), extra(book, 3, at(10))
    rows3 = [balance(BUYER, "free", 301), balance("own", "free", -541), name_row("pause", 1), name_row("outside:bank/x", 3)] + [r for r in final(2) if r.get("account") not in (BUYER, "own")]
    add("writer-changes-in-between", [one, enter(d1, after([c0, d1], half + [name_row("pause", 1)])), enter(d2, after([c0, d1, d2], final(2) + [name_row("pause", 1)])), enter(d3, after([c0, d1, d2, d3], rows3))],
        "The turn moves the position of the second entry and adds the name of a pause. Neither counts for the end, so the state in the book record is still reached.")
    c1_paused = {**c1, "recorded_at": at(11, 5), "since": at(9, 1), "names": by_name(called("pause"), called(SCOPE))}
    after_carry = extra(book, 2, at(11, 10))
    rows_after = [balance(BUYER, "free", 301), balance("own", "free", -541), name_row("pause", 1), name_row("outside:bank/x", 2)] + [r for r in final(1) if r.get("account") not in (BUYER, "own")]
    cases.append(story("carry-states-a-pause", [19, 48], [one, enter(c1_paused, after([c0, c1_paused], final(1) + [name_row("pause", 1)])),
                                 enter(entry(2, "carry", at(11, 6), book, postings=postings((BUYER, "free", 1), ("own", "free", -1))), WRONG),
                                 enter(after_carry, after([c0, c1_paused, after_carry], rows_after))],
        "A carry entry states the pause itself. The name pause is left out when comparing with carried.state, so carrying ends and post follows.", book_record="book"))
    risky = paid_in("outside:bank/block 8 invoice 2", FRIEND, 60, None, until=at(9, day=20))
    lent = lambda book: entry(0, "carry", at(9), book, records=[digest(risky)], names=[called(risky["name"])], postings=postings((FRIEND, "held", 60), ("reversible", "held", -60)))
    held = [balance(FRIEND, "held", 60), balance("reversible", "held", -60), name_row(risky["name"], 0)]
    takes = book_record(carried={"last": "block 9", "state": state(held), "keeper": KEEPER}, nonce="book-4")
    came = lent(digest(takes))
    cases.append(story("money-that-can-still-be-taken-back", [48, 54], [enter(came, after([came], held, True), also="rows")], "The payment keeps its name and its record, so that the last step or a return finds it.", book_record=takes))
    write("older-ledgers", "A book that takes over an older ledger. Its balances are posted first, against own. Steps as in the group books, and book_record is the first record of the book.", cases, {"book": record, "c0": c0, "c1": c1})


def starts():
    good = dict(checkpoint=head(DAY[:3], R2, at(11, 1)), rows=sorted(R2, key=canonical), last_entry=E2, tiles=path(DAY_NAMES[:3], 2), next=E3)
    cases = [case("continue-from-a-state", [42], after(DAY, R3), **good)]
    for what, change, expect in (("a-row-is-missing", {"rows": good["rows"][1:]}, WRONG), ("a-balance-changed", {"rows": sorted([balance(BUYER, "free", 9999)] + R2[1:], key=canonical)}, WRONG), ("another-last-entry", {"last_entry": E1}, WRONG),
                                 ("a-row-with-another-member", {"rows": [{**good["rows"][0], "note": "x"}] + good["rows"][1:]}, FORM),
                                 ("a-row-of-an-unknown-kind", {"rows": good["rows"] + [{"row": "gift", "account": BUYER}]}, FORM)):
        cases.append(case(what, [42], expect, **{**good, **change}))
    for what, line, expect in (("older-ledger-may-be-on-its-way", "carry", MISSING), ("older-ledger-and-a-new-writer", "turn", MISSING), ("older-ledger-has-ended", "post", None), ("new-writer-without-an-older-ledger", "turn", None)):
        last = entry(1, "post", at(9, 30), records=[digest(FROM_CASH)], names=[called(CASH)], postings=E3["postings"]) if line == "post" else entry(1, line, at(9, 30), records=[name("turn")] if line == "turn" else [], postings=E3["postings"] if line == "carry" else [])
        rows = R0 + ([] if line == "turn" else [balance(FRIEND, "free", 100)]) + ([name_row(CASH, 1)] if line == "post" else [])
        rows = rows if line == "turn" else [balance("own", "free", -5100) if r.get("account") == "own" else r for r in rows]
        two, third = [E0, last], entry(2, "post", at(10), records=[digest(ORDER)], names=[called(SCOPE)], by=BUYER, postings=postings((BUYER, "free", -5), (MAKER, "free", 5)))
        moved = [balance(BUYER, "free", 4995) if r.get("account") == BUYER else r for r in rows] + [balance(MAKER, "free", 5), name_row(SCOPE, 2)]
        cases.append(case(what, [42, 48], expect or after(two + [third], moved), checkpoint=head(two, rows, at(9, 31)), rows=sorted(rows, key=canonical), last_entry=last, tiles=path([digest(e) for e in two], 1), next=third, carried=None if "without" in what else {"last": "shop ledger, block 9", "state": state([]), "keeper": KEEPER}))
    paid = lambda position: N(["wwap.payment", BUYER, "p%d" % position])
    pay = lambda position, whom, minute: entry(position, "post", at(10, minute), records=[name("payment %d" % position)], names=[called(paid(position), None, at(12))], by=BUYER, postings=postings((BUYER, "free", -10), (whom, "free", 10)))
    line = [E0, pay(1, FRIEND, 0)]
    rows = [balance(BUYER, "free", 4990), balance(FRIEND, "free", 10), balance("own", "free", -5000), name_row(BANK, 0), name_row(paid(1), 1, at(12))]
    known, following = dict(checkpoint=head(line, rows, at(10, 1)), rows=sorted(rows, key=canonical), last_entry=line[1], tiles=path([digest(e) for e in line], 1), recent=line), pay(2, MAKER, 2)
    cases.append(case("first-account-of-the-day-was-opened-before", [42, 52], BUSY, "The reader has not seen the payment of 10:00 happen, but its entry shows that the buyer opened an account today.", **known, next=following, rules={**RULES, "accounts_per_day": 1}))
    cases.append(case("two-accounts-a-day", [42, 52], after(line + [following], [balance(BUYER, "free", 4980), balance(MAKER, "free", 10), name_row(paid(2), 2, at(12))] + rows[1:]), **known, next=following, rules={**RULES, "accounts_per_day": 2}))
    closed = lambda who: N(["wwap.acceptance", MAKER, who, "order-7"])
    closes = lambda position, who, minute: entry(position, "post", at(10, minute), records=[name("close")], names=[called(closed(who), None, at(10, minute, day=30))], by=who)
    line = [E0, closes(1, FRIEND, 0)]
    rows, reads_now = R0 + [name_row(closed(FRIEND), 1, at(10, day=30))], dict(last_entry=line[1], tiles=path([digest(e) for e in line], 1), recent=line)
    cases.append(case("strangers-of-the-day-count-from-a-state-too", [42, 52], BUSY, "Neither of the two has an account, so they count as one.", checkpoint=head(line, rows, at(10, 1)), rows=sorted(rows, key=canonical), **reads_now, next=closes(2, MAKER, 2), rules={**RULES, "entries_per_day": 1}))
    again = {**E0, "position": "2", "recorded_at": at(10, 3), "names": [called(closed(FRIEND), None, at(12))], "by": FRIEND, "postings": []}
    cases.append(case("name-of-an-entry-that-a-reader-holds", [41, 42], NOT_NOW, checkpoint=head(line, rows, at(10, 1)), rows=sorted(rows, key=canonical), **reads_now, next=again))
    now, ends = at(13, day=4), "2027-06-02T13:10:00Z"
    days_later = dict(checkpoint=head(DAY, R3, at(12, 50, day=4)), rows=sorted(R3, key=canonical), last_entry=E3, tiles=path(DAY_NAMES, 3), rules=RULES)
    close = lambda order: {"type": "wwap.close", "version": 1, "caller": BUYER, "audience": MAKER, "operation_key": order}
    bars = lambda order: entry(4, "post", now, records=[digest(close(order))], names=[called(N(["wwap.acceptance", MAKER, BUYER, order]), None, ends)], by=BUYER)
    lives = [r for r in R3 if r.get("until") is None or r["until"] > now]
    cases.append(case("refusal-without-the-older-entries", [41, 42], MISSING, "The state does not have the name. The reader cannot know whether an earlier entry has it.", **days_later, next=bars("order-7"), papers=[close("order-7")]))
    cases.append(case("refusal-of-what-an-older-entry-paid", [41, 42], NOT_NOW, "Now the reader holds all entries, and entry 2 paid this order.", **days_later, recent=DAY, next=bars("order-7"), papers=[close("order-7")]))
    cases.append(case("refusal-with-all-older-entries", [41, 42], after(DAY + [bars("order-8")], lives + [name_row(N(["wwap.acceptance", MAKER, BUYER, "order-8"]), 4, ends)]), **days_later, recent=DAY, next=bars("order-8"), papers=[close("order-8")]))
    order = {"type": "wwap.payment", "version": 1, "issuer": BUYER, "payment_id": "p9", "payee": MAKER, "amount": {**EUR, "amount": "10"}, "expires_at": at(20, day=4), "extensions": {"book/1": {"book": BOOK, "term_record": BOOK, "fee": "0"}}}
    paying = entry(4, "post", now, records=[digest(order)], names=[called(N(["wwap.payment", BUYER, "p9"]), None, at(20, day=4))], by=BUYER, postings=postings((BUYER, "free", -10), (MAKER, "free", 10)))
    then = [balance(BUYER, "free", 3790) if r.get("account") == BUYER else balance(MAKER, "free", 1160) if r.get("account") == MAKER else r for r in lives]
    cases.append(case("payment-without-the-older-entries", [41, 42], after(DAY + [paying], then + [name_row(N(["wwap.payment", BUYER, "p9"]), 4, at(20, day=4))]), "What moves money has a date, and its name stays in the state until then. The state is enough.", **days_later, next=paying, papers=[order]))
    risky = paid_in("outside:bank/1/17", BUYER, 2000, until=at(9, day=20))
    comes, spends = outside_step(0, at(9), [risky], [(risky["name"], None)], [("reversible", "free", -2000), (BUYER, "free", 2000)]), entry(1, "post", at(10), records=[digest(ORDER)], names=[called(SCOPE, None, QUOTE_ENDS)], by=BUYER, postings=postings((BUYER, "free", -1500), (MAKER, "free", 1500)))
    paper = paid_out("outside:bank/1/18", risky, 2000)
    returns = outside_step(2, "2028-03-01T09:00:00Z", [paper, risky], [(paper["name"], None), (risky["name"], "0")], [("reversible", "free", 2000), (BUYER, "free", -500), ("missing", "free", -1500)])
    line, rows = [comes, spends], [balance(BUYER, "free", 500), balance(MAKER, "free", 1500), balance("reversible", "free", -2000), name_row(risky["name"], 0), name_row(SCOPE, 1, QUOTE_ENDS)]
    shows = {**head(line, rows, at(10, 1)), "extensions": {"outside/1": [{**EUR, "reversible": "2000", "missing": "0"}]}}
    old = dict(checkpoint=shows, rows=sorted(rows, key=canonical), last_entry=spends, tiles=path([digest(e) for e in line], 1), next=returns, papers=[paper, risky], rules=RULES)
    cases.append(case("return-without-the-earlier-entry", [42, 54], MISSING, "The reader knows the state, and not how the payment came in. It asks for the entries with this name first.", **old))
    cases.append(case("return-with-the-earlier-entry", [42, 55], after(line + [returns], [balance(MAKER, "free", 1500), balance("missing", "free", -1500), name_row(risky["name"], 2), name_row(paper["name"], 2)]), **old, matters=[comes]))
    cases.append(case("checkpoint-hides-the-risk", [42, 56], WRONG, **{**old, "checkpoint": without(shows, "extensions")}, matters=[comes]))
    carried = {**entry(0, "carry", at(9), records=comes["records"], names=comes["names"], postings=comes["postings"])}
    line, bare = [carried, spends], outside_step(2, "2028-03-01T09:00:00Z", [paper, risky], [(paper["name"], None), (risky["name"], "0")], [("own", "free", 2000), ("missing", "free", -2000)])
    from_older = {**old, "checkpoint": {**head(line, rows, at(10, 1)), "extensions": shows["extensions"]}, "tiles": path([digest(e) for e in line], 1)}
    cases.append(case("return-of-a-payment-that-an-older-ledger-entered", [42, 48, 55], after(line + [returns], [balance(MAKER, "free", 1500), balance("missing", "free", -1500), name_row(risky["name"], 2), name_row(paper["name"], 2)]), **from_older, matters=[carried]))
    cases.append(case("return-of-a-payment-that-an-older-ledger-entered-spares-its-owner", [42, 48, 55], WRONG, **{**from_older, "next": bare}, matters=[carried]))
    ends = outside_step(2, at(9, day=20), [risky], [(risky["name"], "0")], [("own", "free", -2000), ("reversible", "free", 2000)])
    asked = [E0, entry(1, "post", at(10), records=[name("order out")], names=[called(name("order"))], by=BUYER, postings=postings((BUYER, "free", -5), (BUYER, "held", 5)))]
    asked.append(entry(2, "post", at(11), records=[name("order out")], names=[called(name("order"), "1")], postings=postings((BUYER, "held", -5), (BUYER, "free", 5)), results=[{"type": "wwap.payment-result", "version": 1, "issuer": A, "result": "refused"}]))
    allowance = entry(3, "post", at(11, 30), records=[name("allowance")], by=BUYER, names=[called(N(["wwap.allowance", BUYER, "a1"]))], postings=postings((BUYER, "free", -5), (BUYER, "held", 5)))
    line, much_later = DAY[:3] + [allowance, {**E3, "position": "4"}], "2028-04-05T00:00:00Z"
    sent = [{**E0, "book": P}, out(1, at(10), transfer(), 0, E3, P)]
    second = out(2, at(10, 1), transfer(transfer_id="t2"), 1, E3, P)
    one_closed = sent + [second, settled(3, at(10, 11), sent[1], taken_in(2, at(10, 5), transfer(), sent[1]), 700)]
    for what, entries, covered, expect in (
            ("orders-can-go-after-400-days", DAY, much_later, ["0", "1", "2", "3"]), ("matter-with-an-end", DAY[:3], much_later, ["0", "1", "2"]), ("exactly-400-days", DAY, "2028-04-04T10:00:00Z", ["0"]), ("one-second-more", DAY, "2028-04-04T10:00:01Z", ["0", "1"]),
            ("money-still-set-aside", line, much_later, ["0", "1", "2", "4"]), ("matter-open-since-an-earlier-entry", DAY[:2], much_later, ["0"]), ("payment-in-transit", sent, much_later, ["0"]), ("later-payment-in-transit", one_closed, much_later, ["0", "1"]),
            ("payment-that-can-still-be-taken-back", [comes], much_later, []), ("payment-that-became-final", [comes, spends, ends], "2028-04-23T09:00:01Z", ["0", "1", "2"]), ("payment-whose-last-step-is-younger", [comes, spends, ends], "2028-04-23T09:00:00Z", ["1"]),
            ("order-out-under-way", asked[:2], much_later, ["0"]), ("order-out-that-ended", asked, much_later, ["0", "1", "2"])):
        cases.append(case(what, [43], {"may_delete": expect}, entries=entries, covered=covered, keep_seconds=34560000))
    line_401 = DAY[:3] + [entry(3, "turn", at(11, 30), records=[name("turn")]), entry(4, "members", at(12), records=[name("next book record")])]
    cases.append(case("members-and-turn-stay-after-401-days", [43], {"may_delete": ["0", "1", "2"]}, "Records of turn and members are never deleted. The payment outside of entry 0 is final and as old.", entries=line_401, covered="2028-04-06T00:00:00Z", keep_seconds=34560000))
    write("starts", "A reader that starts from the state of a covered checkpoint and enters the next entry, and which entries have signed records that a holder may delete. carried is that of the first book record. recent are the entries before it that the reader holds, when they matter, and at least those of the last 86,400 seconds. matters are the earlier entries of open matters that the reader has. papers are the signed records of the next entry, when the reader has to check them. covered is issued_at of the newest covered checkpoint, "
          "and may_delete lists the positions of these entries.", cases)


def rebuilds():
    c2, c3, end = head(DAY[:2], R1, at(10, 1)), head(DAY[:3], R2, at(11, 1)), next_term(DAY[:3])[1]
    line = DAY[:3] + [end, {**E3, "position": "4", "recorded_at": at(12, 30)}]
    last, names = head(line, R4, at(12, 31), term=1), [digest(e) for e in line]
    other = head([E0, {**E1, "nonce": "other"}], R1, at(10, 1))
    cases = []

    def add(what, expect, note=None, **change):
        cases.append(case(what, [26], expect, note, **{**dict(checkpoints=[c2, last, c3], names=names, entries=line[::-1]), **change}))
    report = {"size": "5", "issued_at": at(12, 31), "missing": [], "conflicts": []}
    add("everything-found", report)
    add("entries-are-missing", {**report, "missing": ["1", "3"]}, "The reader cannot compute the state, and says what it lacks.", entries=[E0, E2, line[4]])
    add("found-entry-was-changed", {**report, "missing": ["1"]}, entries=[E0, {**E1, "nonce": "other"}, E2, end, line[4]])
    add("a-covered-checkpoint-contradicts", {**report, "conflicts": [1]}, checkpoints=[last, other])
    add("only-an-older-head", {"size": "3", "issued_at": at(11, 1), "missing": [], "conflicts": []}, "Nobody showed the newer one, so the report has the age.", checkpoints=[c2, c3], names=names[:3])
    add("tiles-of-another-history", WRONG, names=names[:4] + [name("x")])
    add("state-is-another-one", WRONG, checkpoints=[{**last, "state": state(R3)}])
    add("missing-entries-do-not-hide-a-conflict", {**report, "conflicts": [0, 3], "missing": ["1", "4"]},
        checkpoints=[other, last, c3, other], entries=[end, E0, E2, E0])
    add("a-checkpoint-of-another-book", WRONG, checkpoints=[last, head([], [], at(9), book=name("other book"))])
    add("a-later-issue-of-the-same-checkpoint", {**report, "issued_at": at(12, 32)},
        checkpoints=[last, {**last, "issued_at": at(12, 32)}, c3])
    short = {"size": "2", "issued_at": at(10, 1), "conflicts": [0], "missing": []}
    add("two-histories-at-the-same-instant", short, "The tiles identify one history. Neither cancels the contradiction.",
        checkpoints=[other, c2], names=names[:2], entries=[E1, E0])
    add("two-histories-in-the-opposite-order", {**short, "conflicts": [1]},
        checkpoints=[c2, other], names=names[:2], entries=[E1, E0])
    wrong_state = {**last, "state": state(R3)}
    add("same-history-and-a-wrong-state", WRONG, checkpoints=[last, wrong_state])
    add("same-history-and-a-wrong-state-reversed", WRONG, checkpoints=[wrong_state, last])
    new = turn([E0], at(11, 2))
    changed = [E0, entry(1, "turn", at(11, 3), records=[digest(new)])]
    latest = head(changed, R0, at(11, 4), epoch=1, writer=B)
    pending = {"size": "2", "issued_at": at(11, 4), "missing": [], "conflicts": [], "longer": [1]}
    add("an-earlier-epoch-has-more-entries", pending, "Ask for a path in the longer history before reporting a conflict.",
        checkpoints=[latest, c3], names=[digest(e) for e in changed], entries=changed)
    add("a-longer-history-and-a-gap", {**pending, "missing": ["0"], "longer": [0]},
        checkpoints=[c3, latest], names=[digest(e) for e in changed], entries=changed[1:])
    write("rebuilds", "What a reader reports that rebuilds a book from several holders. checkpoints are covered ones, names are the digests in the lowest tiles of the newest one, and entries are those that were found. "
          "missing has positions. conflicts gives the indices of checkpoints whose prefixes disagree. longer, when needed, gives indices still needing a path in a longer history.", cases)


def key_limits():
    limit = lambda keeper, one, total, asset=EUR: {**asset, "record_keeper": keeper, "max_per_operation": str(one), "max_total": str(total)}
    cases = []
    for what, limits, expect in (
            ("names-the-present-writer", [limit(None, 5, 5), limit(A, 100, 900)], (100, 900)), ("names-a-later-writer", [limit(B, 100, 900)], (100, 900)), ("names-two-writers", [limit(A, 100, 700), limit(B, 80, 900)], (80, 700)),
            ("two-writers-before-the-fallback", [limit(None, 1, 2), limit(A, 25, 80), limit(B, 15, 100)], (15, 80)),
            ("another-keeper-leaves-the-fallback", [limit(None, 5, 20), limit(STRANGER, 1, 2)], (5, 20)),
            ("names-nobody", [limit(None, 50, 60)], (50, 60)), ("names-another-record-keeper", [limit(STRANGER, 50, 60)], None), ("another-exponent", [limit(A, 50, 60, {**EUR, "exponent": 2})], None)):
        cases.append(case(what, [34], NOT_YOU if expect is None else dict(zip(("max_per_operation", "max_total"), map(str, expect))), limits=limits, writers=[A, B], **EUR))
    for what, kind, by_core, position, ended, expect in (
            ("order-entered-before-the-revocation", "wwap.payment", False, 7, 8, True), ("order-entered-after-the-revocation", "wwap.payment", True, 9, 8, False), ("order-without-a-revocation", "wwap.payment", True, 7, None, True),
            ("consent-after-the-revocation", "wwap.book-consent", False, None, 8, False), ("statement-before-the-revocation", "wwap.cosign", True, None, 8, True), ("checkpoint-after-the-revocation", "wwap.checkpoint", False, None, None, False)):
        cases.append(case(what, [51], {"counts": expect}, record_type=kind, by_core=by_core, position=position, ended=ended))
    write("key-limits", "Which limits of a working key apply at a book, where writers has every present and earlier writer of it, and whether the authority behind a signature counts. by_core is the answer of WIR-021 and WIR-023, "
          "position the place of the entry that the record decides about, and ended the place of the entry that ends the authority.", cases)


def quotes():
    payment = [{"rail": "clearing", "record_keeper": writer} for writer in (A, B)]
    request = {"type": "wwap.request", "version": 1, "request_id": "question-1", "caller": BUYER, "audience": MAKER, "service_id": "echo",
               "input": {"media_type": "text/plain", "size": "5", "digest": raw_digest(b"ready")}, "usage": ["read"], "payment": payment,
               "required_profiles": ["wwap:provider/1"], "optional_profiles": [], "issued_at": at(9), "expires_at": at(9, 10), **SIGNED}
    terms = {"rights": ["read"], "deliver_within_seconds": 30, "retain_seconds": 86400, "refund": "charge-on-ready", "documents": [],
             "payees": [{"identity": MAKER, "role": "provider", "amount": "1200"}]}
    quote = {"type": "wwap.quote", "version": 1, "quote_id": "quote-1", "issuer": MAKER, "caller": BUYER, "request_digest": digest(request),
             "service_id": "echo", "terms": terms, "price": {**EUR, "amount": "1200"}, **payment[0], "selected_profiles": ["wwap:provider/1"],
             "issued_at": at(9), "expires_at": at(13), "extensions": {"book/1": {"book": BOOK, "term_record": BOOK, "fee": "0"}}, "critical_extensions": ["book/1"], **SIGNED}
    named = lambda **k: {**quote, **k}
    cases = [case(what, [31], expect, quote=named(**change), book_record="first") for what, change, expect in (
        ("paid-from-a-book", {}, OK), ("kept-by-another-writer", {"record_keeper": B}, OK), ("keeper-is-no-writer", {"record_keeper": C}, WRONG),
        ("another-term", {"extensions": {"book/1": {"book": BOOK, "term_record": name("x"), "fee": "0"}}}, WRONG), ("with-a-fee", {"extensions": {"book/1": {"book": BOOK, "term_record": BOOK, "fee": "1"}}}, WRONG), ("not-critical", {"critical_extensions": []}, FORM), ("extension-without-a-term", {"extensions": {"book/1": {"book": BOOK}}}, FORM))]
    second = next_term(DAY[:3])[0]
    # The change of term is entered at noon. A fresh request and quote follow it.
    again = dict(request, request_id="question-2", issued_at=at(12, 2), expires_at=at(12, 12))
    renewed = named(quote_id="quote-2", issued_at=at(12, 3), request_digest=digest(again),
                    extensions={"book/1": {"book": BOOK, "term_record": digest(second), "fee": "0"}})
    cases.append(case("paid-from-a-book-in-its-second-term", [31], OK, quote=renewed, book_record="second"))

    def purchase(what, expect, offer=quote, *, asks=request, current="first", when=at(10), **changes):
        acceptance = {"type": "wwap.acceptance", "version": 1, "operation_key": "purchase-1", "caller": BUYER, "audience": MAKER,
                      "quote_digest": digest(offer), "max_total": offer["price"], "issued_at": when, "expires_at": at(13), **SIGNED, **changes}
        cases.append(case(what, [31, 64], expect, request=asks, quote=offer, acceptance=acceptance, assets=[EUR], book_record=current, at=when))

    purchase("a-core-purchase-from-a-book", OK)
    purchase("the-book-does-not-define-a-new-rail", refused("UNSUPPORTED_CRITICAL"), named(rail="example"))
    purchase("another-offered-writer", OK, named(record_keeper=B))
    purchase("the-provider-cannot-keep-a-book-payment", WRONG, named(rail="prepaid", record_keeper=MAKER))
    purchase("a-book-payment-cannot-use-test-credit", WRONG, named(rail="test-credit"))
    only_b = dict(request, payment=payment[1:])
    purchase("a-writer-not-in-the-request", WRONG, named(request_digest=digest(only_b)), asks=only_b)
    purchase("a-changed-request-for-the-same-book", WRONG, asks=dict(request, request_id="different"))
    purchase("the-term-changed-before-acceptance", WRONG, current="second", when=at(12, 5))
    purchase("a-fresh-quote-in-the-next-term", OK, renewed, asks=again, current="second", when=at(12, 5))
    purchase("the-acceptance-binds-the-term-through-the-quote", WRONG, renewed, asks=again,
             current="second", when=at(12, 5), quote_digest=digest(quote))
    purchase("do-not-repeat-the-book-on-the-acceptance", FORM, extensions=quote["extensions"], critical_extensions=["book/1"])
    purchase("the-acceptance-ended-first", refused("NOT_CURRENT"), issued_at=at(9, 30), expires_at=at(10))
    purchase("one-second-before-the-quote-expires", OK, when=at(12, 59, 59))
    purchase("the-money-arrived-as-the-quote-expired", refused("QUOTE_EXPIRED"), when=at(13), issued_at=at(12, 59, 59))
    purchase("the-acceptance-offers-one-less", refused("LIMIT_TOO_LOW"), max_total={**EUR, "amount": "1199"})

    with_order = named(extensions={**quote["extensions"], "order/1": {"order_digest": name("order")}}, critical_extensions=["book/1", "order/1"])
    cases += [case("order-paid-from-a-book", [31], OK, quote=with_order, book_record="first", understood=["order/1"]), case("order-that-the-caller-does-not-understand", [31], refused("UNSUPPORTED_CRITICAL"), quote=with_order, book_record="first")]
    proof, elsewhere = certificate(DAY[:2], R1, (1,), at(10, 1)), {"extensions": {"book/1": {"book": name("x"), "term_record": name("x"), "fee": "0"}}}
    for what, record, change, expect in (("receipt-in-an-entry", RECEIPT, {}, {"position": "1"}), ("receipt-that-is-also-signed", {**RECEIPT, **SIGNED}, {}, {"position": "1"}), ("receipt-changed", {**RECEIPT, "receipt_id": "r2"}, {}, WRONG),
                                         ("receipt-of-another-issuer", RECEIPT, {"record_keeper": B}, WRONG), ("receipt-of-another-book", RECEIPT, elsewhere, WRONG)):
        cases.append(case(what, [32], expect, quote=named(**change), record=record, certificate=proof))
    order = {"type": "wwap.payment", "version": 1, "issuer": BUYER, "record_keeper": A, "payment_id": "p1", "extensions": {"book/1": {"book": BOOK, "term_record": BOOK, "fee": "5"}}, "critical_extensions": ["book/1"]}
    for what, change, expect in (("payment-for-this-book", {}, {"fee": "5"}), ("payment-names-only-the-writer", {"extensions": {}, "critical_extensions": []}, WRONG), ("payment-for-another-book-of-this-writer", elsewhere, WRONG),
                                 ("payment-names-the-book-without-force", {"critical_extensions": []}, WRONG), ("payment-to-another-record-keeper", {"record_keeper": C}, WRONG)):
        elsewhere_fee = {"extensions": {"book/1": {"book": name("x"), "term_record": name("x"), "fee": "5"}}}
        cases.append(case(what, [31], expect, order={**order, **(elsewhere_fee if change is elsewhere else change)}, book=BOOK, writers=[A, B]))
    body = {"operation": None, "answer": None, "content": None, "receipt": RECEIPT, "with": [proof], "objects": [], "evidence": {"identity_records": [], "delegations": [], "revocations": []}}
    for what, change, expect in (("whole-reply-with-its-proof", {}, {"positions": ["1"]}), ("whole-reply-without-its-proof", {"with": []}, MISSING), ("whole-reply-with-another-receipt", {"receipt": {**RECEIPT, "receipt_id": "r2"}}, WRONG)):
        cases.append(case(what, [32], expect, quote=quote, body={**body, **change}))
    # Short records here isolate the book proof. The parent protocol checks each result's fields.
    result = {"type": "wwap.payment-result", "version": 1, "issuer": A, "payment_digest": digest(EVENT)}
    entries = [E0, E1, {**E2, "results": [result]}]
    older = certificate(entries, R2, (1,))
    later = certificate(entries, R2, (2,))
    together = certificate(entries, R2, (1, 2))
    for what, papers, expect in (
            ("one-proof-two-results", [RECEIPT, result, together], {"positions": ["1", "2"]}),
            ("each-result-has-its-proof", [RECEIPT, result, older, later], {"positions": ["1", "2"]}),
            ("the-same-proofs-in-reverse-order", [RECEIPT, result, later, older], {"positions": ["1", "2"]}),
            ("one-result-two-checkpoints", [older, RECEIPT, proof], {"positions": ["1"]}),
            ("a-signed-copy-in-submit-still-needs-its-entry", [{**result, **SIGNED}, older], WRONG),
            ("a-different-result-has-no-proof", [RECEIPT, result, older], WRONG)):
        submit = {"records": papers, "objects": [], "evidence": body["evidence"]}
        cases.append(case(what, [32], expect, quote=quote, body=submit))
    for what, change, expect in (
            ("the-second-certificate-proves-the-receipt", {"with": [later, older]}, {"positions": ["1"]}),
            ("a-provider-operation-is-not-a-statement-of-the-book",
             {"operation": {"type": "wwap.operation", "version": 1, "issuer": MAKER, **SIGNED}}, {"positions": ["1"]}),
            ("a-certificate-for-another-book-alone", {"with": [{**proof, "book": OTHER}]}, MISSING),
            ("a-writer-signature-with-the-proof", {"receipt": {**RECEIPT, **SIGNED}}, {"positions": ["1"]}),
            ("a-writer-signature-without-a-proof", {"receipt": {**RECEIPT, **SIGNED}, "with": []}, MISSING)):
        cases.append(case(what, [32], expect, quote=quote, body={**body, **change}))
    write("quotes", "A quote that is paid from a book, other orders for a book, and the statements of the book about it. book_record is the present book record that the caller accepts. In the cases with a certificate or a whole reply body, expect has the position of the entry that proves each record without signatures. "
          "A reply gives positions in result order (operation, receipt, then the records in the message), ignoring the order of proofs. Short results test the proof link only. "
          "With a request, check the quote and the acceptance under Core and LDG-031 at the given time, after signature and head verification. assets is the list from the manifest. The input is the five bytes of ready. Without a request, check just the named Ledger rule. Signatures are placeholders. understood lists other critical extensions the caller knows.", cases, {"first": FIRST, "second": second})


def ways():
    """LDG-063 and LDG-064: what writers state about ways between books, the ways that follow from it, and how much a caller moves."""
    book, dollars = {x: name("way " + x) for x in "ABCDEFG"}, {"asset_id": "fiat:USD", "exponent": 6}
    row = lambda x, asset=EUR, position="0": {"book": book[x], **asset, "position": position}
    says = lambda came, goes, asset=EUR: {side: sorted((row(x, asset) for x in others), key=lambda w: w["book"]) for side, others in (("from", came), ("to", goes))}
    cents, cases = {**EUR, "exponent": 2}, []
    for what, stated, ordinary, expect, note in (
            ("direct", {"A": says("", "B"), "B": says("A", "")}, "", [""], None), ("one-clearing-book", {"A": says("", "C"), "B": says("C", "")}, "", ["C"], "Nobody has read the manifest of c. The lists of the first and the last book are enough."),
            ("two-ways-the-shorter-first", {"A": says("", "BC"), "B": says("AC", "")}, "", ["", "C"], None), ("two-clearing-books", {"A": says("", "C"), "B": says("D", ""), "C": says("A", "D"), "D": says("C", "B")}, "", ["CD"], None),
            ("three-clearing-books", {"A": says("", "C"), "B": says("D", ""), "C": says("A", "E"), "D": says("E", "B")}, "", ["CED"], None),
            ("four-are-too-many", {"A": says("", "C"), "B": says("D", ""), "C": says("A", "E"), "E": says("C", "F"), "F": says("E", "D"), "D": says("F", "B")}, "", [], None),
            ("an-ordinary-book-between", {"A": says("", "C"), "B": says("C", ""), "C": says("A", "B")}, "C", [], "Its manifest does not name the profile for clearing, so it takes payments for its own accounts only."),
            ("one-of-two-is-ordinary", {"A": says("", "CD"), "B": says("CD", ""), "C": says("A", "B"), "D": says("A", "B")}, "C", ["D"], None),
            ("two-books-between-and-one-is-ordinary", {"A": says("", "C"), "B": says("D", ""), "C": says("A", "D"), "D": says("C", "B")}, "D", [], None),
            ("nothing-in-common", {"A": says("", "C"), "B": says("D", ""), "C": says("A", ""), "D": says("", "B")}, "", [], None), ("wrong-direction", {"A": says("C", ""), "B": says("", "C")}, "", [], None),
            ("the-book-that-gives-the-limit-counts", {"A": says("", "B"), "B": says("", "")}, "", [], None), ("another-asset", {"A": says("", "B", dollars), "B": says("A", "", dollars)}, "", [], None), ("another-exponent", {"A": says("", "B", cents), "B": says("A", "", cents)}, "", [], None),
            ("no-book-twice", {"A": says("C", "C"), "B": says("C", "C"), "C": says("AB", "AB")}, "", ["C"], None), ("nobody-states-anything", {}, "", [], None)):
        cases.append(case(what, [27, 63], {"ways": [[book[c] for c in via] for via in expect]}, note, stated={book[k]: v for k, v in stated.items()}, clearing=sorted(book[k] for k in "CDEF" if k not in ordinary), first=book["A"], last=book["B"], **EUR))
    good = [{"book": book["C"], **says("AB", "AB")}]
    for what, value, critical, expect in (
            ("empty-list-of-books", [], [], FORM), ("as-written", good, [], OK), ("listed-as-critical", good, ["book-ways/1"], FORM), ("from-not-sorted", [{**good[0], "from": good[0]["from"][::-1]}], [], FORM), ("one-way-twice", [{**good[0], "to": good[0]["to"][:1] * 2}], [], FORM), ("a-way-to-itself", [{**good[0], "to": [row("C")]}], [], WRONG),
            ("without-a-position", [{**good[0], "to": [without(row("A"), "position")]}], [], FORM), ("the-same-book-twice", good * 2, [], FORM), ("a-book-without-ways", [{**good[0], "from": [], "to": []}], [], OK)):
        cases.append(case(what, [63], expect, value=value, critical_extensions=critical))
    for what, price, free, opens, expect in (
            ("nothing-to-pay-and-no-account", 0, None, 100, 0), ("existing-account-with-nothing-free", 50, 0, 100, 50),
            ("new-account", 180, None, 100, 180), ("new-account-and-a-small-price", 50, None, 100, 100), ("something-is-there", 180, 30, 100, 150), ("enough-is-there", 180, 180, 100, 0), ("more-than-enough", 180, 500, 100, 0)):
        cases.append(case(what, [64], {"amount": str(expect)}, price=str(price), free=None if free is None else str(free), opens_with=str(opens)))
    write("ways", "How money gets from one book to another. value is what stands in book-ways/1 of a manifest. In the cases with stated, ways has every list via that leads from the book first to the book last, the shortest first and then in the order of the names. stated has for each book whose manifest was read what stands there, "
          "and clearing the books whose writer names the profile wwap:book-clearing/1. In the cases with price, amount is what the caller brings to the book of the quote. free is null when it has no account there, and 0 means that no transfer is needed.", cases)


def payment_to_q():
    _, _, limit = opening(Q, FRIEND, 100, [(BOOK, 1000)])
    return out(2, at(10), transfer(book=BOOK), 0, limit, book=BOOK)


def reads():
    tile, row, signed = path(DAY_NAMES, 1)[0], canonical(R1[0]), head(DAY[:2], R1, at(10, 1))
    names = sorted([DAY_NAMES[1], raw_digest(unb64(tile)), raw_digest(row), digest(signed)])
    objects = [b64(canonical(E1)), tile, b64(row), b64(canonical(signed))]
    cases = [case("everything", [37], {"found": names}, names=names, objects=objects), case("one-is-left-out", [37], {"found": [DAY_NAMES[1]]}, names=names, objects=objects[:1]),
             case("not-asked-for", [37], WRONG, names=names, objects=objects + [b64(canonical(E2))]), case("twice", [37], WRONG, names=names, objects=objects + objects[:1]),
             case("no-record-and-not-asked-for", [37], WRONG, names=names, objects=[b64(b"\x00\x01")])]
    for what, wanted, expect, note in (("newest-entry-of-a-matter", [SCOPE], ["2"], "The name ended at 12:00. The payer gets the entry that paid all the same."), ("newest-entries-of-two-names", sorted([SCOPE, QUOTE]), ["1", "2"], None), ("name-that-no-entry-has", [name("x")], [], None)):
        cases.append(case(what, [37], {"positions": expect}, note, entries=DAY, newest=wanted))
    cases += [case("question-to-the-present-writer", [31, 37], {"answers": True}, asked=B, writer=B), case("question-to-another-writer", [31, 37], ENDED, "a was the writer before.", asked=A, writer=B)]
    question = {"type": "wwap.book-read", "version": 1, "issuer": None, "audience": None, "book": BOOK, "known_term": None, "positions": [], "names": names, "nonce": "q1", "issued_at": at(9)}
    nothing = {"identity_records": [], "delegations": [], "revocations": []}
    ask, reply = {"record": question, "evidence": nothing}, {"certificate": certificate(), "objects": objects, "evidence": nothing}
    for what, body, is_reply, expect in (("question", ask, False, {"body": "success"}), ("question-with-another-member", {**ask, "with": []}, False, FORM), ("reply", reply, True, {"body": "success"}), ("reply-without-certificate", without(reply, "certificate"), True, FORM)):
        cases.append(case(what, [37], expect, body=body, reply=is_reply))
    readers = book_record(book=BOOK, previous=BOOK, term="1", enter_by=at(13), rules={**RULES, "readers": [STRANGER]})
    sent = payment_to_q()
    closing = {**E0, "kind": "limit", "postings": [], "names": [], "limits": [{"book": Q, **EUR, "amount": "5"}]}
    for what, item, asker, given, more in (
            ("member-reads-an-entry", E1, D, True, {}), ("owner-reads-an-entry", E1, BUYER, True, {}), ("stranger-reads-an-entry", E1, STRANGER, False, {}), ("signer-reads-an-entry", E1, MAKER, True, {"signers": [MAKER]}),
            ("admitted-by-the-rules", E1, STRANGER, True, {"term": "readers"}), ("everyone-reads-a-limit", closing, STRANGER, True, {}), ("next-book-reads-a-payment", sent, STRANGER, True, {"books": [Q]}),
            ("another-book-reads-a-payment", sent, STRANGER, False, {"books": [OTHER]})):
        cases.append(case(what, [38], {"given": given}, entry=item, asker=asker, **{**dict(signers=[], books=[]), **more}))
    cases.append(case("positions-out-of-order", [37], {"positions": ["2"]}, entries=DAY[::-1], newest=[SCOPE]))
    cases += _reads_dead_writer()
    write("reads", "Questions and replies of wwap.book-read. found lists the requested names that the objects answer. positions gives the newest position for each name in newest, once per position. For a Core question, asked receives it and writer is the present writer. "
          "given says whether the asker may receive the item under the current term (first if omitted). signers signed records named by this entry, books have the asker as a writer or member. "
          "For a proposed term, not_accepted lists record digests that do not count and working those signed only by working keys.", cases, {"first": FIRST, "readers": readers})


def _reads_dead_writer():
    """LDG-038 cases for writers that are no members, strangers carrying a turn, former writers, rows/nodes, and consented next terms."""
    writer_only, next_writer = name("writer only"), name("next writer")
    with_writer = book_record(writers=[A, writer_only], nonce="book-writer-only")
    writer_turn = turn(DAY[:1], at(10, 20), 1, writer_only, at(9, 1), book=digest(with_writer))
    former = book_record(book=BOOK, previous=BOOK, term="1", issuer=B, writers=[B, NEW], members=sorted([B, C, D, NEW]), enter_by=at(13), nonce="book-former")
    next_book = book_record(book=BOOK, previous=BOOK, term="1", issuer=A, writers=[A, next_writer], members=sorted([A, B, C, NEW]), enter_by=at(13), nonce="book-next")
    skipped = {**next_book, "term": "2"}
    few = consents(next_book, [B, NEW, next_writer])
    enough = consents(next_book, [B, C, NEW, next_writer])
    out = []

    def add(what_id, asker, given, kind="entry", note=None, **more):
        term = more.get("term", FIRST)
        item = {**E1, "book": term["book"] or digest(term)} if kind == "entry" else None
        base = {"entry": item, "signers": [], "books": []}
        out.append(case(what_id, [38], {"given": given}, note, asker=asker, what=kind, **{**base, **more}))
    for kind in ("entry", "row", "node"):
        add("nonmember-writer-reads-" + kind, writer_only, True, kind, term=with_writer)
        add("stranger-with-turn-reads-" + kind, STRANGER, False, kind, "A stranger that carries a signed turn of the writer is neither writer nor member.", term=with_writer, turn=writer_turn)
        add("former-writer-reads-" + kind, A, False, kind, "a was a writer of term 0 and is not named in term 1.", term=former)
        add("next-term-member-before-quorum-" + kind, NEW, False, kind, "Only two present members (a and b) have consented.", next_term=next_book, consents=few)
        add("next-term-writer-before-quorum-" + kind, next_writer, False, kind, "Only two present members (a and b) have consented.", next_term=next_book, consents=few)
        add("next-term-member-after-quorum-" + kind, NEW, True, kind, next_term=next_book, consents=enough)
        add("next-term-writer-after-quorum-" + kind, next_writer, True, kind, next_term=next_book, consents=enough)
    guarded_next = book_record(**BY_HAND, members=sorted([A, B, C, NEW]), enter_by=at(13), nonce="planned")
    more_standby = {**guarded_next, "standby": sorted([*RESERVE[1:4], RESERVE[6]])}
    for kind in ("entry", "row", "node"):
        add("standby-member-reads-" + kind, RESERVE[0], True, kind, "It keeps a copy, and otherwise it could not take the place of a member.", term=GUARDED)
    add("standby-member-of-another-term-reads-an-entry", RESERVE[6], False, term=GUARDED)
    add("next-standby-member-before-quorum", RESERVE[6], False, term=GUARDED, next_term=more_standby, consents=consents(more_standby, [B, NEW, RESERVE[6]]))
    add("next-standby-member-after-quorum", RESERVE[6], True, term=GUARDED, next_term=more_standby, consents=consents(more_standby, [B, C, NEW, RESERVE[6]]))
    add("owner-cannot-read-row", BUYER, False, "row", entry=E1)
    add("owner-cannot-read-node", BUYER, False, "node", entry=E1)
    add("admitted-reader-reads-row", STRANGER, True, "row", term="readers")
    add("admitted-reader-reads-node", STRANGER, True, "node", term="readers")
    add("next-term-consent-not-accepted", NEW, False, "entry", "With c's consent not accepted, fewer than quorum present members agree.", next_term=next_book, consents=enough, not_accepted=[digest(consents(next_book, [C])[0])])
    add("next-term-wrong-term-number", NEW, False, "entry", next_term=skipped, consents=consents(skipped, [B, C, NEW, next_writer]))
    add("entry-belongs-to-another-book", A, False, entry={**E1, "book": OTHER})
    add("public-entry-belongs-to-another-book", STRANGER, False, entry=entry(0, "limit", at(10), OTHER, limits=[{"book": Q, **EUR, "amount": "5"}]))
    add("only-a-working-key-consented", NEW, False, "row", next_term=next_book, consents=enough, working=[digest(enough[1])])
    add("issuer-used-only-a-working-key", NEW, False, "node", next_term=next_book, consents=enough, working=[digest(next_book)])
    add("two-consents-of-one-member", NEW, False, "entry", next_term=next_book, consents=few + consents(next_book, [B], at(8, 6)))
    add("consent-for-a-different-proposal", NEW, False, "row", next_term=next_book, consents=few + consents(skipped, [C]))
    add("one-working-key-and-three-identity-keys", NEW, True, "node", next_term=next_book, consents=enough + consents(next_book, [D]), working=[digest(enough[1])])
    add("a-signer-can-see-no-node", MAKER, False, "node", entry=E1, signers=[MAKER])
    return out


def lists():
    c1, c2, c3 = head(DAY[:1], R0, at(9, 1)), head(DAY[:2], R1, at(10, 1)), head(DAY[:3], R2, at(11, 1))
    by_b = head(DAY[:2], R1, at(10, 41), 1, B)
    t1, t2 = turn(DAY[:2], at(10, 20), covered=at(9, 1)), turn(DAY[:2], at(10, 40), 2, covered=at(9, 1))
    new = book_record(book=BOOK, previous=BOOK, term="1", members=sorted([A, B, C, NEW]), enter_by=at(13), nonce="book-2", issued_at=at(11, 30))
    later = head(DAY[:1], R0, at(13), term=1)
    covers = lambda c: [c] + all_say((A, C, D), "checkpoint", c)
    cases = []
    from_older, by_rescue = book_record(carried={"last": "shop ledger, block 1", "state": state([]), "keeper": KEEPER}, nonce="book-o"), rescued(G_LINE, at(11, 1))
    of_the_rescue = [G_SEALS[2]] + all_say((A, C, D), "checkpoint", G_SEALS[2]) + for_rescue("stop", by_rescue, G_LINE, (A, C, RESERVE[0])) + for_rescue("rescue-seen", by_rescue, G_LINE, (RESERVE[0], C), ROUND) + for_rescue("rescue", by_rescue, G_LINE, RESERVE[:3], ROUND)
    agreed, again = consents(new), consents(new, when=at(8, 6))
    for what, listed, kept, more in (
            ("consents-of-one-signer", agreed + again[:1], [1, 2, 3], {"terms": {"0": "first", "1": "second"}}),
            ("consent-of-a-member-of-the-term-before", [*agreed, *consents(new, [D]), *consents(new, [STRANGER])], [0, 1, 2, 3], {"terms": {"0": "first", "1": "second"}}), ("consent-to-a-record-that-is-not-known", agreed, [], {}),
            ("consent-of-the-keeper-of-an-older-ledger", consents(from_older, [B, KEEPER, STRANGER]), [0, 1], {"terms": {"0": "takes-over"}}), ("consent-of-a-keeper-that-the-book-does-not-name", consents(FIRST, [KEEPER]), [], {}),
            ("statements-of-a-rescue", of_the_rescue, [0, 1, 2, 3, 4, 5, 7, 9, 10, 11], {"terms": {"0": "guarded", "1": "rescue"}}),
            ("newest-checkpoint-of-a-writer", [c1, c3, c2], [1], {}), ("one-for-each-writer", [c2, by_b, c3], [1, 2], {}), ("a-stranger-signed", [{**c3, "writer": STRANGER}, c1], [1], {}), ("a-member-that-is-no-writer", [{**c3, "writer": C}], [], {}),
            ("each-kind-of-statement", [say(C, "checkpoint", c1), say(C, "checkpoint", c2), say(C, "turn", t1), say(C, "turn", t2), say(D, "checkpoint", c1)], [1, 3, 4], {}), ("newest-turn", [t1, t2], [1], {}),
            ("term-before-size", [c3, later], [1], {"terms": {"0": "first", "1": "second"}}), ("term-not-known", [c1, later], [0], {}), ("same-size-later", [{**c2, "issued_at": at(10, 30)}, c2], [0], {}),
            ("proof-of-a-fault-stays", [c3, c1, c2], [0, 1, 2], {"faults": [1, 2]}),
            ("proof-of-the-covered-one-stays", covers(c2) + [c3, say(C, "checkpoint", c3)], [0, 1, 2, 3, 4, 5], {"proofs": [[0, 1, 2, 3]]}),
            ("covered-one-without-its-proof", covers(c2) + [c3, say(C, "checkpoint", c3)], [1, 3, 4, 5], {}),
            ("newer-covered-one-extends-it", covers(c2) + covers(c3), [4, 5, 6, 7], {"proofs": [[0, 1, 2, 3], [4, 5, 6, 7]]}),
            ("newer-covered-one-does-not-extend-it", covers(c2) + covers(c3), [0, 1, 2, 3, 4, 5, 6, 7], {"proofs": [[0, 1, 2, 3], [4, 5, 6, 7]], "extended": False})):
        cases.append(case(what, [47], {"kept": kept}, listed=listed, **{**dict(terms={"0": "first"}, faults=[], proofs=[], extended=True), **more}))
    write("lists", "Which records about a book a public list keeps, as positions in listed. terms names the book record of each known term, faults has the positions of the records that prove a fault, "
          "and proofs the positions of each covered checkpoint with what proves it. extended says whether the newest of these extends the others.", cases, {"first": FIRST, "second": new, "takes-over": from_older, "guarded": GUARDED, "rescue": by_rescue})


def rules():
    """What LDG-005, LDG-041 and LDG-052 ask of the next entry of one book."""
    strict = {**RULES, "entries_per_day": 3, "accounts_per_day": 1, "opens_with": [{**EUR, "amount": "100"}], "prices": [{**EUR, "amount": "2"}]}
    records, cases = {"strict": strict, "rules": RULES, "from-bank": FROM_BANK, "order": ORDER, "event": EVENT, "deposit": E0}, []
    ends = at(20, day=3)

    def payment(number, whom, amount, who=BUYER, fee=2):
        return {"type": "wwap.payment", "version": 1, "issuer": who, "payment_id": "p%d" % number, "payee": whom, "amount": {**EUR, "amount": str(amount)}, "expires_at": ends, "extensions": {"book/1": {"book": BOOK, "term_record": BOOK, "fee": str(fee)}}}

    def pay(position, when, whom, amount, expect, price=2, who=BUYER, fee=2, order=None, **k):
        """One step: a payment, whose number is the position unless order is given."""
        order = order or payment(position, whom, amount, who, fee)
        item = entry(position, "post", when, **{**dict(records=[digest(order)], names=[called(N(["wwap.payment", who, order["payment_id"]]), None, max(when, ends))], by=who,
                                                       postings=postings((who, "free", -amount - price), (whom, "free", amount), *([("own", "free", price)] if price else []))), **k})
        return go(item, expect, order)

    def add(what, numbers, steps, note=None, given="strict"):
        cases.append(story(what, numbers, steps, note, books=[BOOK], rules=given))
    go = lambda item, expect, *shown: at_book(BOOK, item, expect, *shown)
    begin = [go("deposit", [balance(BUYER, "free", 5000), balance("own", "free", -5000)], "from-bank")]
    left = lambda buyer, own, *others: [balance(BUYER, "free", buyer), balance("own", "free", own), *(balance(who, "free", x) for who, x in others)]
    one = begin + [pay(1, at(10), MAKER, 100, left(4898, -4998, (MAKER, 100)))]
    add("price-is-missing", [52], begin + [pay(1, at(10), MAKER, 100, WRONG, 0), pay(1, at(10), MAKER, 100, WRONG, 1), one[1]])
    add("price-is-too-high", [52], begin + [pay(1, at(10), MAKER, 100, WRONG, 3, fee=5), pay(1, at(10), MAKER, 100, left(4898, -4998, (MAKER, 100)), fee=5)], "The owner allows up to 5, and the book takes its price of 2.")
    add("price-above-what-the-owner-allows", [52], begin + [pay(1, at(10), MAKER, 100, TOO_LOW, 2, fee=1), pay(1, at(10), MAKER, 100, TOO_LOW, 1, fee=1)])
    add("account-opened-with-too-little", [52], begin + [pay(1, at(10), MAKER, 99, WRONG), one[1], pay(2, at(10, 1), MAKER, 1, left(4895, -4996, (MAKER, 101)))], "The smallest credit counts only for the first one.")
    add("second-account-of-the-day", [52], one + [pay(2, at(10, 1), FRIEND, 100, BUSY), pay(2, "2027-03-02T09:59:59Z", FRIEND, 100, BUSY), pay(2, at(10, day=2), FRIEND, 100, left(4796, -4996, (MAKER, 100), (FRIEND, 100)))],
        "The first account was opened at 10:00, and 86,400 seconds later the next one can be.")
    holds = entry(1, "post", at(9, 30), records=[digest(ORDER)], names=[called(SCOPE)], by=BUYER, postings=postings((BUYER, "free", -50), (BUYER, "held", 50)))
    more = [go(holds, left(4950, -5000) + [balance(BUYER, "held", 50)], "order"), pay(2, at(10), MAKER, 100, left(4848, -4998, (MAKER, 100)) + [balance(BUYER, "held", 50)]),
            pay(3, at(10, 1), MAKER, 5, left(4841, -4996, (MAKER, 105)) + [balance(BUYER, "held", 50)])]
    freed = entry(4, "post", at(11), records=[digest(ORDER)], names=[called(SCOPE, "1", at(12))], by=BUYER, postings=postings((BUYER, "held", -50), (FRIEND, "free", 50)))
    add("fourth-entry-of-the-day", [52], begin + more + [pay(4, at(10, 2), MAKER, 5, BUSY), go(freed, left(4841, -4996, (MAKER, 105), (FRIEND, 50)), "order")],
        "To set money aside costs no price and counts as an entry. Money that was set aside reaches its owner, although the buyer has used up the day and the amount is too small to open an account.")
    emptied, back = one[:1] + [pay(1, at(10), MAKER, 4998, [balance(MAKER, "free", 4998), balance("own", "free", -4998)])], lambda who, revision: {**RECEIPT, "revision": revision, "caller": who}
    small = lambda expect, *results, day=1: pay(3, at(11, day=day), BUYER, 50, expect, who=MAKER, results=list(results))
    add("refund-to-an-account-that-has-ended", [52], emptied + [pay(2, at(10, 30), FRIEND, 100, [balance(MAKER, "free", 4896), balance(FRIEND, "free", 100), balance("own", "free", -4996)], who=MAKER), small(BUSY), small(WRONG, day=2), small(BUSY, back(MAKER, "1")),
                                                              small([balance(MAKER, "free", 4844), balance(FRIEND, "free", 100), balance(BUYER, "free", 50), balance("own", "free", -4994)], back(BUYER, "2"))],
        "The buyer spent everything, and the seller has opened one account this day. An ordinary payment of 50 has to wait and is too small. A refund of 50 comes with the new receipt of the purchase and opens the account. The receipt of a purchase by somebody else changes nothing.")
    add("somebody-else-is-not-stopped", [52], one + [pay(2, at(10, 1), FRIEND, 98, WRONG, who=MAKER), pay(2, at(10, 1), BUYER, 98, left(4996, -4996), who=MAKER)])
    add("signed-by-somebody-else", [3, 10], begin + [{**pay(1, at(10), MAKER, 100, NOT_YOU, records=[digest(EVENT)]), "shown": ["event"]}])
    held_again = {**holds, "position": "2", "names": [called(SCOPE, "1")]}
    add("order-sets-money-aside-twice", [41], begin + [more[0], go(held_again, WRONG, "order"), go({**held_again, "names": [called(SCOPE)]}, NOT_NOW, "order")], given="rules")
    first, once = payment(1, MAKER, 700), pay(1, at(10), MAKER, 700, left(4300, -5000, (MAKER, 700)), 0)
    paid_name = N(["wwap.payment", BUYER, "p1"])
    again = lambda when, expect, **k: pay(2, when, MAKER, 700, expect, 0, order=first, **k)
    add("payment-twice", [5, 41], begin + [once, again(at(10, 1), NOT_NOW), again(at(10, 1), WRONG, names=[called(paid_name, "1", ends)]), again(at(10, 1), WRONG, names=[])], "The payment counts once, whatever the writer says about its name.", "rules")
    other = payment(2, FRIEND, 300)
    double = lambda *names: go(entry(2, "post", at(10, 1), records=sorted([digest(first), digest(other)]), names=by_name(called(N(["wwap.payment", BUYER, "p2"]), None, ends), *names), by=BUYER,
                                     postings=postings((BUYER, "free", -1000), (MAKER, "free", 700), (FRIEND, "free", 300))), WRONG, first, other)
    add("payment-twice-beside-a-new-one", [5, 41], begin + [once, double(), double(called(paid_name, "1", ends))], "The second payment is new and has its name. The first one was booked before.", "rules")
    strays = [without(payment(3, MAKER, 700), "extensions"), {**payment(3, MAKER, 700), "extensions": {"book/1": {"book": N("another book"), "term_record": BOOK, "fee": "2"}}}]
    add("payment-that-names-another-book", [31], begin + [pay(1, at(10), MAKER, 700, WRONG, 0, order=stray) for stray in strays], "The first payment names no book at all, and the second one another book.", "rules")
    add("payment-with-another-end", [41], begin + [pay(1, at(10), MAKER, 700, WRONG, 0, names=[called(paid_name, None, at(11))]), pay(1, at(10), MAKER, 700, WRONG, 0, names=[called(paid_name)]), once], None, "rules")
    too_late = at(21, day=3)
    nothing = lambda when, expect, **k: again(when, expect, **{**dict(postings=[], results=[{"type": "wwap.payment-result", "version": 1, "issuer": A, "payment_digest": digest(first), "result": "refused", "recorded_at": when}]), **k})
    add("booked-payment-is-refused-later", [5, 41], begin + [once, nothing(too_late, NOT_NOW), nothing(too_late, WRONG, names=[called(paid_name, "1", too_late)])], "The name has left the state, but entry 1 has it. A member that holds all entries sees that the payment was booked.", "rules")
    add("payment-that-came-too-late", [41], begin + [{**nothing(too_late, begin[0]["expect"]), "entry": {**nothing(too_late, OK)["entry"], "position": "1"}}], None, "rules")
    of_limit = lambda amount, book=P: entry(1, "limit", at(10), limits=most(amount, book))
    gives = lambda amount, book, expect: go(of_limit(amount, book), begin[0]["expect"]["rows"] + [limit_row(book, amount)] if expect is OK else expect)
    add("limit-above-the-rules", [28, 52], begin + [gives(1001, P, NOT_YOU), gives(1, Q, NOT_YOU), gives(1000, P, OK)], "Otherwise a writer could give any amount to a book of its own and take it from there.", {**RULES, "limits": most(1000, P)})
    add("limit-of-zero-needs-no-rule", [28, 52], begin + [gives(0, Q, OK)], None, "rules")
    closed_by = lambda who: {"type": "wwap.close", "version": 1, "caller": who, "audience": MAKER, "operation_key": "order-7"}
    shut = lambda position, who, expect, **k: go(entry(position, "post", at(10), **{**dict(records=[digest(closed_by(who))], names=[called(N(["wwap.acceptance", MAKER, who, "order-7"]), None, "2027-05-30T10:10:00Z")], by=who), **k}), expect, closed_by(who))
    nobody, same = [name("made at home %d" % i) for i in range(4)], begin[0]["expect"]["rows"]
    add("identities-without-an-account-count-as-one", [52], begin + [shut(i + 1, who, same if i < 3 else BUSY) for i, who in enumerate(nobody)] + [shut(4, BUYER, same)], "Anybody can make identities at home. Three entries a day are for all of them together, and the buyer has three of its own.")
    add("close-without-its-signer-in-by", [3, 52], begin + [shut(1, FRIEND, WRONG, by=None), shut(1, FRIEND, same)], None, "rules")
    invented, twice = paid_in(BANK, BUYER, 5000, issuer=A), {**E0, "position": "1"}
    by_a = {**E0, "records": [digest(invented)]}
    add("money-that-the-writer-invents", [5], [go(by_a, NOT_YOU, invented), go("deposit", MISSING), begin[0]], "Only a witness that the rules name can say that money came from outside.", "rules")
    add("money-in-a-book-without-witnesses", [5], [go("deposit", NOT_YOU, "from-bank")], None, {**RULES, "witnesses": []})
    add("another-amount-than-the-witness-saw", [5], [go({**E0, "postings": postings((BUYER, "free", 5001), ("own", "free", -5001))}, NOT_YOU, "from-bank")], None, "rules")
    add("another-account-than-the-witness-saw", [5], [go({**E0, "postings": postings((MAKER, "free", 5000), ("own", "free", -5000))}, NOT_YOU, "from-bank")], None, "rules")
    add("another-name-than-the-witness-saw", [5], [go({**E0, "names": [called("outside:bank/other")]}, NOT_YOU, "from-bank")], None, "rules")
    of_another_book = paid_in(BANK, BUYER, 5000, book=name("book n"))
    add("statement-for-another-book", [5], [go({**E0, "records": [digest(of_another_book)]}, NOT_YOU, of_another_book)], None, "rules")
    ordered = {**FROM_BANK, "type": "wwap.payment"}
    add("another-record-of-the-witness", [5], [go({**E0, "records": [digest(ordered)]}, NOT_YOU, ordered)], None, "rules")
    add("same-money-twice", [5, 41], begin + [go(twice, NOT_NOW, "from-bank"), go({**twice, "names": [called(BANK, "0")]}, WRONG, "from-bank")], "With its last place the name would say that the same matter goes on. Then one statement would count twice.", "rules")
    add("money-from-outside-with-an-end", [5, 41], [go({**E0, "names": [called(BANK, None, at(12))]}, WRONG, "from-bank"), begin[0]], "After this end the same money could come again.", "rules")
    second, later = {**FROM_BANK, "issuer": STRANGER}, {**FROM_BANK, "issued_at": at(8, 1)}
    both = lambda other, expect, *shown: go({**E0, "records": sorted([digest(FROM_BANK), digest(other)])}, expect, "from-bank", *(shown or [other]))
    differs = {**second, "account": MAKER}
    add("two-witnesses-needed", [5, 52], [go("deposit", NOT_YOU, "from-bank"), both(later, NOT_YOU), both(differs, NOT_YOU), both({**second, "amount": {**EUR, "amount": "4999"}}, NOT_YOU), both(second, begin[0]["expect"]["rows"])],
        "One witness alone, the same one twice, or two that say different things are not enough. The money comes once.", {**RULES, "witnesses": [{"account": "bank", "identity": x} for x in sorted([WITNESS, STRANGER])], "witnesses_needed": 2})
    closing = {"type": "wwap.close", "version": 1, "caller": BUYER, "audience": MAKER, "operation_key": "order-7"}
    closes = lambda until: entry(1, "post", at(10), records=[digest(closing)], names=[called(SCOPE, None, until)], by=BUYER)
    late_order = {**E1, "position": "2", "recorded_at": "2027-05-30T10:09:59Z", "names": [called(SCOPE, None, None)], "spent": [], "results": []}
    after_it = {**late_order, "recorded_at": "2027-05-30T10:10:00Z"}
    add("close-without-an-acceptance", [41], begin + [go(closes(at(10, day=30)), WRONG, closing), go(closes("2027-05-30T10:10:00Z"), begin[0]["expect"]["rows"], closing), go(late_order, NOT_NOW, "order"),
                                                                   go(after_it, NOT_NOW, "order")],
        "The name keeps the acceptance out of every book for 90 days and 600 seconds, and longer where the entries are there. No acceptance of a quote that existed at the close can then still be in time.", "rules")
    paid = [go(holds, left(4950, -5000) + [balance(BUYER, "held", 50)], "order"),
            go(entry(2, "post", at(10), records=[digest(EVENT)], names=[called(SCOPE, "1", at(12))], by=MAKER, postings=postings((BUYER, "held", -50), (MAKER, "free", 50))), left(4950, -5000, (MAKER, 50)), "event")]
    late_close = entry(3, "post", at(13), records=[digest(closing)], names=[called(SCOPE, None, "2027-05-30T13:10:00Z")], by=BUYER)
    add("late-close-of-a-paid-order", [5, 31, 41], begin + paid + [go(late_close, NOT_NOW, closing), go({**late_close, "names": [called(SCOPE, "2", at(13))]}, WRONG, closing)],
        "The quote ended at 12:00, and so did the name. The order was paid at 10:00 all the same, and the close gets this result and no entry.", "rules")
    paused = {**closes("2027-05-30T10:10:00Z"), "since": at(9), "names": by_name(called("pause"), called(SCOPE, None, "2027-05-30T10:10:00Z"))}
    add("close-that-also-states-a-pause", [3, 19, 41], begin + [go(paused, begin[0]["expect"]["rows"], closing)], None, "rules")
    ended = entry(2, "post", at(11), records=[digest(closing)], names=[called(SCOPE, "1", at(12))], by=BUYER, postings=postings((BUYER, "held", -50), (BUYER, "free", 50)))
    add("close-after-an-acceptance", [41], begin + [more[0], go(ended, begin[0]["expect"]["rows"], closing)], "The name ends with the quote.", "rules")
    # A different matter cannot stand in for the operation being closed.
    first_close = closes("2027-05-30T10:10:00Z")
    other = N(["wwap.acceptance", MAKER, BUYER, "order-8"])
    for label, incomplete in (
            ("close-without-its-operation-name", {**first_close, "names": []}),
            ("close-names-another-operation", {**first_close, "names": [called(other, None, "2027-05-30T10:10:00Z")]}),
            ("close-with-only-the-pause", {**paused, "names": [called("pause")]})):
        add(label, [41], begin + [go(incomplete, WRONG, closing), go(first_close, begin[0]["expect"]["rows"], closing)],
            "Refuse the entry. The correct close at this position can still take effect.", "rules")
    add("close-releases-without-its-name", [41], begin + [more[0], go({**ended, "names": []}, WRONG, closing),
                                                          go(ended, begin[0]["expect"]["rows"], closing)],
        "Releasing the hold must also update its name.", "rules")
    write("rules", "What the rules of a book allow. " + ENTER_AT, cases, records)


def comparisons():
    c1, c2, c3 = head(DAY[:1], R0, at(9, 1)), head(DAY[:2], R1, at(10, 1)), head(DAY[:3], R2, at(11, 1))
    other = head([E0, {**E1, "nonce": "other"}, E2], R2, at(11, 2))
    names = [digest(e) for e in (E0, {**E1, "nonce": "other"}, E2)]
    same, longer, shorter = {"checkpoint": c2, "tiles": path(DAY_NAMES[:2], 1)}, {"checkpoint": c3, "tiles": path(DAY_NAMES[:3], 1)}, {"checkpoint": c1, "tiles": path(DAY_NAMES[:2], 0)}
    cases = []
    for what, shown, waits, expect, note in (
            ("two-holders-show-the-same", [same, same], False, {"do": "go on"}, None), ("one-shows-a-longer-one", [longer], False, {"do": "go on"}, None), ("nobody-answers", [], False, {"do": "tell the user"}, "No payment stops."),
            ("only-shorter-ones", [shorter, shorter], False, {"do": "tell the user"}, None), ("one-contradicts", [same, {"checkpoint": other, "tiles": path(names, 1)}], False, CONFLICT, "The book has shown two histories."),
            ("large-credit-and-one-holder", [same], True, {"do": "wait"}, None), ("large-credit-and-two-holders", [same, longer], True, {"do": "go on"}, None),
            ("large-credit-and-a-contradiction", [same, {"checkpoint": other, "tiles": path(names, 1)}], True, CONFLICT, None)):
        cases.append(case(what, [46], expect, note, relied=c2, shown=shown, waits=waits))
    for what, shown, expect in (
            ("one-holder-answers-twice", [dict(same, holder=A), dict(longer, holder=A)], {"do": "wait"}),
            ("two-holders-agree-on-the-same-head", [dict(same, holder=A), dict(same, holder=B)], {"do": "go on"}),
            ("a-holder-contradicts-its-first-answer", [dict(same, holder=A), dict(same, holder=B),
                                                       dict(checkpoint=other, tiles=path(names, 1), holder=A)], CONFLICT),
            ("holder-shows-another-book", [same, dict(same, checkpoint={**c2, "book": GB})], WRONG)):
        cases.append(case(what, [46], expect, relied=c2, shown=shown, waits=True))
    write("comparisons", "What a book does with the covered checkpoints of another book that holders show in 24 hours. relied is the one on which it relied, tiles is the path of the last entry of the shorter history in the longer one, "
          "and waits says that a credit above compare_above depends on the answer. holder names the source of an answer. When it is omitted, each answer comes from a different holder.", cases)


if __name__ == "__main__":
    for group in (forms, quorums, books, rules, outside, histories, states, certificates, members, pauses, restarts, member_changes, replacements, rescues, competitions, older_entries, conflicts, comparisons, transfers, clearing, older_ledgers, starts, rebuilds, key_limits, quotes, ways, reads, lists):
        group()
