#!/usr/bin/env python3
"""Make the test vectors for WWAP Core. Every key here is public and must never be used for anything else.

    python3 standard/tools/make_core_vectors.py            all groups
    python3 standard/tools/make_core_vectors.py encoding   chosen groups

A signature is taken from the present files when its bytes did not change and it verifies. Delete
vectors/core first to make every signature again. The result is the same.
"""

import copy
import hashlib
import json
import multiprocessing
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wwap_core as core  # noqa: E402
from slh_dsa import SLHDSA  # noqa: E402

FAST = "slh-dsa-shake-128f"
FUTURE = "urn:example:future-suite/1"
SECOND = "test-shake256-512"  # the digest algorithm for vectors only
BOTH = {"algorithms": ["shake256-512", SECOND]}  # the reader of this case implements both
OUT = os.path.join(core.HERE, "vectors", "core")
KEYS, PENDING = {}, []


def test_key(name, suite=FAST):
    engine = SLHDSA(suite)
    seed = hashlib.shake_256(b"WWAP PUBLIC TEST KEY " + name.encode()).digest(3 * engine.n)
    public, secret = engine.keypair(*(seed[i * engine.n:(i + 1) * engine.n] for i in range(3)))
    entry = {"key_id": core.key_id(suite, public), "suite": suite, "public_key": core.b64(public)}
    return {"entry": entry, "secret": secret, "engine": engine}


def key(name):
    """A test key. A name that begins with future- gives a key of a suite that nobody implements."""
    if name not in KEYS and name.startswith("future-"):
        public = core.b64(hashlib.shake_256(name.encode()).digest(48))
        KEYS[name] = {"entry": {"key_id": core.key_id(FUTURE, core.unb64(public)), "suite": FUTURE, "public_key": public}}
    if name not in KEYS:
        KEYS[name] = test_key(name)
    return KEYS[name]


def entries(*names):
    return sorted((key(n)["entry"] for n in names), key=lambda e: e["key_id"])


def sign(record, *names):
    """Return the record with empty signatures. settle() fills them, many at a time."""
    record = {k: v for k, v in record.items() if k != "signatures"}
    record["signatures"] = [{"suite": key(n)["entry"]["suite"], "key_id": key(n)["entry"]["key_id"], "value": ""} for n in names]
    PENDING.append((record, names))
    return record


def _signature(job):
    message, name, known = job
    if name.startswith("future-"):
        return core.b64(hashlib.shake_256(b"no real signature" + message).digest(64))
    made = key(name)
    if known and made["engine"].verify(message, core.unb64(known), core.unb64(made["entry"]["public_key"])):
        return known
    return core.b64(made["engine"].sign(message, made["secret"]))


def settle():
    known = {}
    for name in os.listdir(OUT):
        with open(os.path.join(OUT, name), "rb") as file:
            for record in core.parse_file(file.read()).get("records", {}).values():
                known.update({(core.digest(record), s["key_id"]): s["value"] for s in record["signatures"]})
    jobs = [(core.signed_bytes(record), name, known.get((core.digest(record), key(name)["entry"]["key_id"])))
            for record, names in PENDING for name in names]
    with multiprocessing.Pool(min(6, os.cpu_count() or 1)) as pool:
        values = iter(pool.map(_signature, jobs, chunksize=1))
    for record, names in PENDING:
        for item in record["signatures"]:
            item["value"] = next(values)
    PENDING.clear()


def spoiled(record, position=0):
    """The same record with one changed bit in one signature."""
    record = copy.deepcopy(record)
    value = bytearray(core.unb64(record["signatures"][position]["value"]))
    value[0] ^= 1
    record["signatures"][position]["value"] = core.b64(bytes(value))
    return record


def ident(text):
    return core.b64(hashlib.shake_256(b"WWAP test identifier " + text.encode()).digest(16))


def commitment(threshold, *names, algorithm="shake256-512"):
    return {"keys_digest": core.digest({"type": "wwap.key-set", "version": 1, "keys": entries(*names), "threshold": threshold}, algorithm), "threshold": threshold}


def first(label, threshold, now, following, at="2026-12-01T00:00:00Z", signers=None):
    return sign({"type": "wwap.identity", "version": 1, "sequence": "0", "identity": None, "previous": None,
                 "keys": entries(*now), "threshold": threshold, "next": following, "nonce": ident(label),
                 "issued_at": at}, *(signers or now[:threshold]))


def later(before, start, threshold, now, following, signers, at="2026-12-10T00:00:00Z", **changes):
    """signers has the names of the new keys and of the keys in the record before it."""
    return sign({"type": "wwap.identity", "version": 1, "sequence": str(int(before["sequence"]) + 1),
                 "identity": core.digest(start), "previous": core.digest(before), "keys": entries(*now),
                 "threshold": threshold, "next": following, "nonce": ident(before["nonce"]), "issued_at": at, **changes}, *signers)


def money(amount, asset="fiat:EUR", exponent=6):
    return {"asset_id": asset, "exponent": exponent, "amount": str(amount)}


def write(name, about, cases, records=None):
    ids = [case["id"] for case in cases]
    assert len(ids) == len(set(ids)), name
    head = {"document": "WWAP-CORE", "document_version": 1, "group": name, "about": about}
    text = json.dumps(head, indent=1, ensure_ascii=False)[:-2]
    if records:
        used = json.dumps(cases)
        records = {k: v for k, v in records.items() if json.dumps(k) in used or k in ("caller", "provider", "agent", "desk")}
        text += ',\n "records": {\n' + ",\n".join(
            "  " + json.dumps(k) + ": " + json.dumps(v, ensure_ascii=False) for k, v in records.items()) + "\n }"
    text += ',\n "cases": [\n' + ",\n".join("  " + json.dumps(c, ensure_ascii=True) for c in cases) + "\n ]\n}\n"
    json.loads(text)
    with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8") as file:
        file.write(text)
    print(f"{name}: {len(cases)} cases, {len(text)} bytes")


def case(name, rules, expect, **given):
    return {"id": name, "requirements": rules, **given, "expect": expect}


def refused(code):
    return {"error": code}


GOOD = {"accepted": True}


def encoding():
    def text(name, raw, expect):
        raw = raw if isinstance(raw, bytes) else raw.encode("utf-8")
        return case(name, ["WIR-001", "WIR-002"], expect, bytes=raw.hex())

    deep = lambda n: '{"a":' * (n - 1) + "{}" + "}" * (n - 1)
    lists = lambda n: '{"a":' + "[" * (n - 1) + "]" * (n - 1) + "}"
    ok = lambda t: {"canonical": t.encode("utf-8").hex()}
    bad = refused("MALFORMED")
    write("encoding", "Read bytes as hexadecimal. Return an object with canonical (the canonical bytes "
          "in lowercase hexadecimal) or error (the refusal code).", [
        text("order-and-space", ' { "b" : 1 , "a" : [ true , null ] } ', ok('{"a":[true,null],"b":1}')),
        text("order-by-utf16", '{"\ufb33":1,"\U0001f600":2,"\u00f6":3,"1":4}', ok('{"1":4,"\u00f6":3,"\U0001f600":2,"\ufb33":1}')),
        text("escapes", r'{"a":"\u0041\/\u20ac\u000a\u001f\"\\"}', ok('{"a":"A/\u20ac\\n\\u001f\\"\\\\"}')),
        text("no-normalization", '{"a":"e\u0301"}', ok('{"a":"e\u0301"}')),
        text("null-character-and-noncharacter", '{"a":"\\u0000\uffff"}', ok('{"a":"\\u0000\uffff"}')),
        text("largest-integer", '{"a":9007199254740991,"b":-9007199254740991}', ok('{"a":9007199254740991,"b":-9007199254740991}')),
        text("nesting-64", deep(64), ok(deep(64))), text("nesting-65", deep(65), bad),
        text("nesting-64-with-arrays", lists(64), ok(lists(64))), text("nesting-65-with-arrays", lists(65), bad),
        text("integer-too-large", '{"a":9007199254740992}', bad),
        text("whole-number-with-fraction", '{"a":1.0}', bad), text("exponent", '{"a":1e2}', bad),
        text("negative-zero", '{"a":-0}', bad), text("not-a-number", '{"a":NaN}', bad), text("leading-zero", '{"a":01}', bad),
        text("duplicate", '{"a":1,"a":1}', bad), text("duplicate-after-escape", r'{"a":1,"\u0061":2}', bad),
        text("duplicate-inside", '{"a":{"b":1,"b":1}}', bad), text("byte-order-mark", b'\xef\xbb\xbf{"a":1}', bad),
        text("invalid-utf8", b'{"a":"\xff"}', bad), text("unpaired-surrogate", r'{"a":"\ud800"}', bad),
        text("two-values", '{"a":1}{"a":1}', bad), text("trailing-comma", '{"a":1,}', bad), text("array", "[1]", bad), text("empty", "", bad),
    ])


def digests():
    record = {"type": "wwap.lookup", "version": 1, "nonce": "n", "value": "\u20ac"}
    signed = dict(record, signatures=[{"suite": "x", "key_id": "y", "value": "z"}])
    other = dict(record, version=2)
    show = lambda r: {"signed_bytes": core.signed_bytes(r).hex(), "digest": core.digest(r)}
    raw = lambda name, data: case(name, ["WIR-012"], {"digest": core.raw_digest(data)}, bytes=data.hex())
    public = bytes(range(32))
    write("digests", "The records here show bytes only and are not complete records. Return an object. "
          "For record return digest and signed_bytes (lowercase hexadecimal). When algorithm is given, "
          "return only digest under that algorithm. For bytes (hexadecimal) return only the raw digest "
          "as digest. For public_key (base64url) and suite return only key_id.", [
        case("record", ["WIR-011", "WIR-012"], show(record), record=record),
        case("signatures-do-not-count", ["WIR-011", "WIR-012"], show(record), record=signed),
        case("version-changes-the-label", ["WIR-011"], show(other), record=other),
        case("second-algorithm", ["WIR-012", "WIR-013"], {"digest": SECOND + ":" + hashlib.shake_256(SECOND.encode() + b"\x00" + b"wwap.lookup/1\x00" + core.canonical(record)).hexdigest(64)}, record=record, algorithm=SECOND, **BOTH),
        raw("empty-bytes", b""), raw("raw-bytes", b"WWAP"), raw("raw-json-is-not-a-record", core.canonical(record)),
        case("key-id", ["WIR-015"], {"key_id": core.key_id(FAST, public)}, suite=FAST, public_key=core.b64(public)),
        case("key-id-names-the-suite", ["WIR-015"], {"key_id": core.key_id("slh-dsa-shake-128s", public)},
             suite="slh-dsa-shake-128s", public_key=core.b64(public)),
    ])


SIGNATURE_MESSAGE = core.signed_bytes({"type": "wwap.lookup", "version": 1, "nonce": "signature-vector"})


def _example(job):
    suite, context = job
    made = test_key("signature " + suite, suite)
    return made["engine"].sign(SIGNATURE_MESSAGE, made["secret"], context), made["entry"]


def signatures():
    message, cases = SIGNATURE_MESSAGE, []
    jobs = [("slh-dsa-shake-128s", b""), ("slh-dsa-shake-256s", b""), (FAST, b""), (FAST, b"WWAP")]
    with multiprocessing.Pool(3) as pool:
        made = dict(zip(jobs, pool.map(_example, jobs, chunksize=1)))
    for suite in (FAST, "slh-dsa-shake-128s", "slh-dsa-shake-256s"):
        value, entry = made[suite, b""]
        base = {"suite": suite, "public_key": entry["public_key"], "message": message.hex()}
        cases.append(case(suite, ["WIR-014"], {"valid": True}, **base, signature=core.b64(value)))
        if suite == FAST:
            changed = bytes([value[0] ^ 1]) + value[1:]
            cases += [case("changed-signature", ["WIR-014"], {"valid": False}, **base, signature=core.b64(changed)),
                      case("changed-message", ["WIR-014"], {"valid": False}, **{**base, "message": (message + b"x").hex()}, signature=core.b64(value)),
                      case("short-signature", ["WIR-014"], {"valid": False}, **base, signature=core.b64(value[:-1])),
                      case("context-is-not-empty", ["WIR-014"], {"valid": False}, **base, signature=core.b64(made[FAST, b"WWAP"][0]))]
    # This reference has no ML-DSA. The signature was made once with other software, for the same message.
    with open(os.path.join(core.HERE, "tools", "ml_dsa_65_example.json"), encoding="utf-8") as file:
        made = json.load(file)
    value = core.unb64(made["signature"])
    base = {"suite": "ml-dsa-65", "public_key": made["public_key"], "message": message.hex()}
    cases += [case("ml-dsa-65", ["WIR-014"], {"valid": True}, **base, signature=made["signature"]),
              case("ml-dsa-65-changed", ["WIR-014"], {"valid": False}, **base, signature=core.b64(bytes([value[0] ^ 1]) + value[1:]))]
    write("signatures", "Read message as hexadecimal and public_key and signature as base64url. "
          "Return an object with the boolean valid. Omit cases of a suite that you do not implement.", cases)


def forms():
    """Structure only. The signatures name a suite that nobody implements, so no reader mistakes them for real ones."""
    mark = [{"suite": "urn:example:form-only/1", "key_id": "k" + "0" * 32, "value": "AAAA"}]
    who = lambda name: core.raw_digest(name.encode())
    a, b, c = who("a"), who("b"), who("c")
    lookup = {"type": "wwap.lookup", "version": 1, "caller": a, "audience": b, "operation_key": ident("form"), "acceptance_digest": c,
              "nonce": ident("form nonce"), "issued_at": "2026-12-22T10:00:00Z", "signatures": mark}
    quote = {"type": "wwap.quote", "version": 1, "quote_id": ident("form quote"), "issuer": b, "caller": a, "request_digest": c, "service_id": "survey-check",
             "terms": {"rights": ["read", "remember"], "deliver_within_seconds": 600, "retain_seconds": 86400, "refund": "full-if-undelivered", "documents": [],
                       "payees": [{"identity": b, "role": "provider", "amount": "5"}]},
             "price": money(5), "rail": "prepaid", "record_keeper": b, "selected_profiles": ["wwap:provider/1"],
             "issued_at": "2026-12-22T10:00:00Z", "expires_at": "2027-03-22T10:00:00Z", "signatures": mark}
    limits = [{"asset_id": x, "exponent": 6, "record_keeper": None, "max_per_operation": "5", "max_total": "50"} for x in ("fiat:EUR", "fiat:USD")]
    each = [limits[0], *(dict(limits[0], record_keeper=x) for x in sorted((b, c)))]
    papers = sorted(({"title": t, "content": {"media_type": "text/plain", "size": "1", "digest": who(t)}} for t in ("Conditions", "Privacy")), key=lambda x: x["content"]["digest"])
    delegation = {"type": "wwap.delegation", "version": 1, "delegation_id": ident("form delegation"), "identity": a, "identity_sequence": "0",
                  "key": key("form")["entry"], "purposes": ["ask", "spend"], "limits": limits, "not_before": "2026-12-22T10:00:00Z",
                  "expires_at": "2028-01-26T10:00:00Z", "signatures": mark}
    start = {"type": "wwap.identity", "version": 1, "sequence": "0", "identity": None, "previous": None, "keys": entries("form"), "threshold": 1, "next": None,
             "nonce": ident("form identity"), "issued_at": "2026-12-01T00:00:00Z", "signatures": mark}
    pairs = [{"rail": "prepaid", "record_keeper": b}, {"rail": "clearing", "record_keeper": c}]
    manifest = {"type": "wwap.manifest", "version": 1, "issuer": core.digest(start), "identity_records": [start], "delegations": [], "revocations": [], "revision": "7",
                "issued_at": "2026-12-22T10:00:00Z", "expires_at": "2027-03-22T10:00:00Z", "profiles": ["wwap:provider/1"], "services": [], "endpoints": {},
                "suites": [FAST], "limits": {"max_body_bytes": "4194304", "max_operation_seconds": 600}, "assets": [], "payment": pairs, "signatures": mark}
    request = {"type": "wwap.request", "version": 1, "request_id": ident("form request"), "caller": a, "audience": b, "service_id": "survey-check",
               "input": {"media_type": "text/plain", "size": "1", "digest": c}, "usage": ["read"], "payment": [], "required_profiles": [], "optional_profiles": [],
               "issued_at": "2026-12-22T10:00:00Z", "expires_at": "2026-12-22T11:00:00Z", "signatures": mark}
    answer = {"type": "wwap.answer", "version": 1, "operation_key": ident("form"), "issuer": b, "audience": a, "acceptance_digest": c,
              "content": {"media_type": "text/plain", "size": "1", "digest": c}, "sources": [], "limits": [], "issued_at": "2026-12-22T10:00:00Z", "signatures": mark}
    question = {"type": "wwap.open-operations", "version": 1, "caller": a, "audience": b, "since": None, "after": None, "nonce": ident("form nonce"),
                "issued_at": "2026-12-22T10:00:00Z", "signatures": mark}
    low, high = sorted((who("one"), who("two")))
    row = {"acceptance_digest": low, "operation_key": ident("form"), "caller": a, "provider": b, "record_keeper": b, "order_digest": None, "state": "accepted", "still_chargeable": money(5), "delegation": None}
    rows = [row, {**row, "acceptance_digest": high, "order_digest": c, "delegation": c}]
    others = [{"type": "wwap.hold", "digest": low, "open": money(5)}, {"type": "wwap.obligation", "digest": high, "open": money(7)}]
    reply = {"type": "wwap.open-operations-list", "version": 1, "issuer": b, "caller": a, "nonce": ident("form nonce"), "identity_sequence": "0", "revocations": [low, high],
             "operations": rows, "other": others, "balances": [money(9), money(9, "fiat:USD")], "more": False, "recorded_at": "2026-12-22T10:00:01Z", "signatures": mark}
    receipt = {"type": "wwap.receipt", "version": 1, "receipt_id": ident("form receipt"), "revision": "2", "previous": c, "issuer": c, "caller": a, "provider": b, "operation_key": ident("form"),
               "acceptance_digest": c, "answer_digest": None, "rail": "clearing", "charged": money(0), "returned": money(0), "still_chargeable": money(5),
               "payees": [{"identity": b, "role": "provider", "amount": "0"}], "status": "booked", "recorded_at": "2026-12-22T10:20:00Z", "signatures": mark}
    paid_in = {"type": "wwap.paid-in", "version": 1, "issuer": b, "book": None, "name": "outside:bank-1/17", "account": a, "amount": money(2000), "rule": "Invented rule 7, a payer can ask for its money",
               "reversible_until": "2027-03-01T00:00:00Z", "issued_at": "2026-12-22T10:00:00Z", "signatures": mark}
    paid_out = {"type": "wwap.paid-out", "version": 1, "issuer": b, "book": None, "name": "outside:bank-1/18", "account": a, "amount": money(2000), "for": c, "rule": "Invented rule 7, the payer asked for its money", "issued_at": "2026-12-23T10:00:00Z", "signatures": mark}
    named = lambda title, expect, text: case(title, ["WIR-059"], expect, expected_type="wwap.paid-in", record={**paid_in, "name": text})
    without = lambda record, name: {k: v for k, v in record.items() if k != name}
    bad, unknown = refused("MALFORMED"), refused("UNSUPPORTED_RECORD")
    service = {"service_id": "survey-check", "kind": "answer", "title": "Survey check", "description": "Answers one question about a survey", "input_types": ["text/plain"], "output_types": ["text/plain"], "rights": ["read"]}
    serves = lambda name, expect, item: form(name, ["WIR-026"], expect, manifest, services=[item])
    reached = lambda name, expect, **places: form(name, ["WIR-025"], expect, manifest, endpoints={k.replace("_", "-"): [v] for k, v in places.items()})
    stop = {"type": "wwap.revocation", "version": 1, "identity": a, "identity_sequence": "0", "delegation_ids": [ident("form delegation")], "effective_at": "2026-12-22T10:00:00Z", "reason": "Lost", "signatures": mark}
    renamed = lambda name, expect, algorithm, critical=(), **more: dict(form(name, ["WIR-052"], expect, start, extensions={"rehash/1": {"algorithm": algorithm, "digests": [algorithm + ":" + hexes]}}, critical_extensions=list(critical)), **more)
    form = lambda name, rules, expect, record, **changes: case(name, rules, expect, expected_type=record["type"], record={**record, **changes})
    less = lambda name, rules, expect, value, critical=("charge/1",): form(name, rules, expect, answer, extensions={"charge/1": value}, critical_extensions=list(critical))
    lost = lambda name, rules, expect, value, critical=(): form(name, rules, expect, manifest, extensions={"records-lost/1": value}, critical_extensions=list(critical))
    until = lambda name, rules, expect, value, critical=(): form(name, rules, expect, receipt, extensions={"charge-until/1": value}, critical_extensions=list(critical))
    sized = lambda *sizes: dict(quote["terms"], documents=[dict(x, content=dict(x["content"], size=str(size))) for x, size in zip(papers, sizes)])
    month = {"purposes": ["ask", "recover"], "limits": []}
    look = lambda name, rules, expect, **changes: case(name, rules, expect, expected_type="wwap.lookup", record={**lookup, **changes})
    sell = lambda name, rules, expect, **changes: case(name, rules, expect, expected_type="wwap.quote", record={**quote, **changes})
    give = lambda name, rules, expect, **changes: case(name, rules, expect, expected_type="wwap.delegation", record={**delegation, **changes})
    note, gift = "urn:example:note/1", "urn:example:gift/1"
    replaced = ["TRD-014", "WIR-034"]
    implemented = lambda name, expect, value, rules=replaced: dict(look(name, ["WIR-005"], expect, extensions={note: value}, critical_extensions=[note]), implements={note: {"replaces": rules, "definition": c}})
    hexes = a.split(":")[1]
    write("forms", "The structure of one record. expected_type is the type needed here (WIR-003 and WIR-011). "
          "Check the spelling and order of purposes. This check grants no authority. "
          "Check the form of signatures, but do not verify them. "
          "algorithms names the digest algorithms that the reader implements, and is left out when it is shake256-512 alone. "
          "implements holds the extensions under a URI that the reader implements, each with the rules that it replaces and the digest of its definition. "
          "fill says that the text replace is repeated until the canonical record has size bytes.", [
        look("lookup", ["WIR-004"], GOOD), sell("quote-of-90-days", ["WIR-029"], GOOD), give("delegation-of-400-days", ["WIR-022"], GOOD),
        look("unknown-type", ["WIR-003"], unknown, type="wwap.unheard-of"), look("unknown-version", ["WIR-003"], unknown, version=2),
        look("version-0", ["WIR-003"], bad, version=0), look("version-65536", ["WIR-003"], bad, version=65536), look("version-as-text", ["WIR-003"], bad, version="1"),
        case("no-type", ["WIR-003"], bad, expected_type="wwap.lookup", record=without(lookup, "type")),
        case("key-set-is-never-sent", ["WIR-018"], unknown, expected_type="wwap.key-set", record={"type": "wwap.key-set", "version": 1, "keys": [key("form")["entry"]], "threshold": 1}),
        case("another-type", ["WIR-011"], refused("BINDING_MISMATCH"), expected_type="wwap.close", record=lookup),
        look("unknown-member", ["WIR-004"], bad, note="hello"), sell("unknown-member-inside", ["WIR-004"], bad, price=dict(money(5), currency="EUR")),
        case("missing-member", ["WIR-004"], bad, expected_type="wwap.lookup", record=without(lookup, "nonce")),
        look("no-signature", ["WIR-014"], bad, signatures=[]), look("seventeen-signatures", ["WIR-014"], bad, signatures=[dict(mark[0], key_id=f"k{i:032x}") for i in range(17)]),
        look("signature-with-padding", ["WIR-014"], bad, signatures=[dict(mark[0], value="AAA=")]), look("signature-with-unused-bits", ["WIR-014"], bad, signatures=[dict(mark[0], value="AB")]),
        look("longest-signature-of-any-suite", ["WIR-014"], GOOD, signatures=[dict(mark[0], suite="slh-dsa-shake-256f", value=core.b64(bytes(49856)))]),
        look("signature-too-short-for-its-suite", ["WIR-014"], bad, signatures=[dict(mark[0], suite=FAST)]),
        look("signature-of-an-impossible-length", ["WIR-014"], bad, signatures=[dict(mark[0], value="AAAAA")]),
        look("known-extension-in-another-record-type", ["WIR-005"], GOOD, extensions={"charge/1": "blue"}), look("known-critical-extension-in-another-record-type", ["WIR-005"], refused("UNSUPPORTED_CRITICAL"), extensions={"charge/1": ["5"]}, critical_extensions=["charge/1"]),
        look("extension", ["WIR-005"], GOOD, extensions={note: "blue"}), look("extension-with-empty-critical-list", ["WIR-005"], GOOD, extensions={note: "blue"}, critical_extensions=[]),
        look("critical-extension-unknown", ["WIR-005"], refused("UNSUPPORTED_CRITICAL"), extensions={note: "blue"}, critical_extensions=[note]),
        look("critical-extension-absent", ["WIR-005"], refused("UNSUPPORTED_CRITICAL"), extensions={}, critical_extensions=["keep-delegations/1"]),
        implemented("extension-that-replaces-rules", GOOD, {"replaces": replaced, "definition": c, "days": 3}), implemented("replaced-rules-not-named", bad, {"days": 3}), implemented("replacement-in-a-text", bad, "blue"),
        implemented("one-replaced-rule-not-named", bad, {"replaces": replaced[1:], "definition": c}), implemented("definition-changed-after-the-signature", bad, {"replaces": replaced, "definition": b}),
        implemented("definition-not-named", bad, {"replaces": replaced}), implemented("extension-that-replaces-nothing", GOOD, "blue", rules=[]),
        look("critical-extensions-not-sorted", ["WIR-005"], bad, extensions={note: 1, gift: 1}, critical_extensions=[note, gift]),
        look("critical-extension-twice", ["WIR-005"], bad, extensions={note: 1}, critical_extensions=[note, note]),
        look("identifier-with-space", ["WIR-010"], bad, nonce="a b"), look("identifier-of-128", ["WIR-010"], GOOD, nonce="a" * 128),
        look("identifier-of-129", ["WIR-010"], bad, nonce="a" * 129), look("identifier-empty", ["WIR-010"], bad, nonce=""),
        look("digest-in-capitals", ["WIR-012"], bad, caller="shake256-512:" + hexes.upper()), look("digest-too-short", ["WIR-012"], bad, caller="shake256-512:" + hexes[:126]),
        look("digest-algorithm-unknown", ["WIR-013"], refused("UNSUPPORTED_SUITE"), caller="future-512:" + hexes),
        look("leap-day", ["WIR-008"], GOOD, issued_at="2028-02-29T00:00:00Z"), look("no-leap-day", ["WIR-008"], bad, issued_at="2027-02-29T00:00:00Z"),
        look("day-that-does-not-exist", ["WIR-008"], bad, issued_at="2026-02-30T00:00:00Z"), look("leap-second", ["WIR-008"], bad, issued_at="2026-12-31T23:59:60Z"),
        look("year-0000", ["WIR-008"], bad, issued_at="0000-01-01T00:00:00Z"), look("year-0001", ["WIR-008"], GOOD, issued_at="0001-01-01T00:00:00Z"),
        look("fraction-of-a-second", ["WIR-008"], bad, issued_at="2026-12-22T10:00:00.0Z"), look("time-offset", ["WIR-008"], bad, issued_at="2026-12-22T10:00:00+00:00"),
        look("lower-case-z", ["WIR-008"], bad, issued_at="2026-12-22T10:00:00z"),
        sell("period-is-empty", ["WIR-008"], bad, expires_at="2026-12-22T10:00:00Z"), sell("quote-above-90-days", ["WIR-029"], bad, expires_at="2027-03-22T10:00:01Z"),
        give("delegation-above-400-days", ["WIR-022"], bad, expires_at="2028-01-26T10:00:01Z"),
        sell("amount-of-38-digits", ["WIR-006"], GOOD, price=money("9" * 38), terms={**quote["terms"], "payees": [{"identity": b, "role": "provider", "amount": "9" * 38}]}), sell("amount-of-39-digits", ["WIR-006"], bad, price=money("9" * 39)),
        sell("amount-with-leading-zero", ["WIR-006"], bad, price=money("05")), sell("amount-below-zero", ["WIR-006"], bad, price=money("-5")),
        sell("amount-as-number", ["WIR-006"], bad, price=dict(money(5), amount=5)), sell("exponent-31", ["WIR-007"], bad, price=money(5, exponent=31)),
        sell("profile-without-version", ["WIR-027"], bad, selected_profiles=["wwap:provider/latest"]), sell("profile-version-0", ["WIR-027"], bad, selected_profiles=["wwap:provider/0"]),
        sell("rights-not-sorted", ["WIR-003"], bad, terms=dict(quote["terms"], rights=["remember", "read"])),
        sell("paid-result-kept-too-short", ["WIR-030"], bad, terms=dict(quote["terms"], retain_seconds=86399)),
        sell("free-result-not-kept", ["WIR-030"], GOOD, price=money(0), rail="none", terms=dict(quote["terms"], retain_seconds=0, payees=[])),
        give("purposes-not-sorted", ["WIR-022"], bad, purposes=["spend", "ask"]), give("limits-not-sorted", ["WIR-022"], bad, limits=limits[::-1]),
        give("limits-for-each-record-keeper", ["WIR-022"], GOOD, limits=each), give("record-keepers-not-sorted", ["WIR-022"], bad, limits=each[::-1]),
        sell("documents", ["WIR-030"], GOOD, terms=dict(quote["terms"], documents=papers)), sell("documents-not-sorted", ["WIR-030"], bad, terms=dict(quote["terms"], documents=papers[::-1])),
        sell("documents-of-2097152-bytes", ["WIR-030"], GOOD, terms=sized(2097151, 1)), sell("documents-above-2097152-bytes", ["WIR-030"], bad, terms=sized(2097151, 2)),
        look("null-in-place-of-an-absent-member", ["WIR-004"], bad, extensions=None),
        give("one-asset-twice", ["WIR-022"], bad, limits=[limits[0], limits[0]]), give("no-purpose", ["WIR-022"], bad, purposes=[], limits=[]),
        give("name-of-256-characters", ["WIR-048"], GOOD, purposes=["a" * 256], limits=[]),
        give("name-of-257-characters", ["WIR-048"], bad, purposes=["a" * 257], limits=[]),
        give("recovery-for-30-days", ["WIR-022"], GOOD, **month, expires_at="2027-01-21T10:00:00Z"), give("recovery-above-30-days", ["WIR-022"], bad, **month, expires_at="2027-01-21T10:00:01Z"),
        form("manifest", ["WIR-025"], GOOD, manifest), case("manifest-without-payment", ["WIR-025"], bad, expected_type="wwap.manifest", record=without(manifest, "payment")),
        form("manifest-with-no-way-to-pay", ["WIR-025"], bad, manifest, payment=[]), form("manifest-with-one-pair-twice", ["WIR-025"], bad, manifest, payment=[pairs[0], pairs[0]]),
        form("one-rail-with-two-record-keepers", ["WIR-025"], GOOD, manifest, payment=[pairs[1], dict(pairs[1], record_keeper=a)]),
        form("manifest-with-32-pairs", ["WIR-025"], GOOD, manifest, payment=[dict(pairs[1], record_keeper=who(str(n))) for n in range(32)]),
        form("manifest-with-33-pairs", ["WIR-025"], bad, manifest, payment=[dict(pairs[1], record_keeper=who(str(n))) for n in range(33)]),
        form("pair-without-a-record-keeper", ["WIR-025"], bad, manifest, payment=[without(pairs[0], "record_keeper")]),
        serves("service", GOOD, service), serves("service-with-a-price-hint-and-an-extension", GOOD, {**service, "price_hint": money(5), "extensions": {note: "blue"}}),
        serves("service-without-rights", bad, without(service, "rights")), serves("service-with-another-member", bad, {**service, "discount": 5}), serves("service-with-a-hint-that-names-no-asset", bad, {**service, "price_hint": "5"}),
        reached("locators", GOOD, https="https://provider.example", frame_websocket="wss://provider.example:8443", frame_stream="tls://192.0.2.7:9754"), reached("locator-with-a-path", bad, https="https://provider.example/wwap"),
        reached("locator-with-another-scheme", bad, https="http://provider.example"), form("binding-that-is-not-registered", ["WIR-048"], GOOD, manifest, endpoints={"urn:example:radio/1": ["station 7, every evening"]}),
        form("suite-that-is-not-registered", ["WIR-048"], GOOD, manifest, suites=[FAST, FUTURE]),
        give("purpose-that-is-not-registered", ["WIR-048"], GOOD, purposes=["ask", "urn:example:paint/1"], limits=[]),
        form("revocation", ["WIR-023"], GOOD, stop), form("revocation-with-an-extension", ["WIR-023"], GOOD, stop, extensions={note: "blue"}), form("revocation-with-a-critical-extension", ["WIR-023"], bad, stop, extensions={note: "blue"}, critical_extensions=[note]),
        renamed("rehash-in-an-unknown-algorithm", GOOD, "future-512"), renamed("rehash", GOOD, SECOND, **BOTH), renamed("rehash-is-never-critical", bad, SECOND, ["rehash/1"], **BOTH),
        form("answer-of-2097152-bytes", ["WIR-035"], GOOD, answer, content={"media_type": "text/plain", "size": "2097152", "digest": c}), form("answer-above-2097152-bytes", ["WIR-035"], bad, answer, content={"media_type": "text/plain", "size": "2097153", "digest": c}),
        lost("records-lost", ["WIR-053"], GOOD, "2026-12-22T09:00:00Z"), lost("records-lost-without-an-instant", ["WIR-053"], bad, True), lost("records-lost-is-never-critical", ["WIR-005"], bad, "2026-12-22T09:00:00Z", ["records-lost/1"]),
        form("request", ["WIR-028"], GOOD, request), form("request-with-ways-to-pay", ["WIR-028"], GOOD, request, payment=pairs), case("request-without-payment", ["WIR-028"], bad, expected_type="wwap.request", record=without(request, "payment")),
        less("lower-charge", ["WIR-041"], GOOD, ["5", "0"]), less("lower-charge-with-numbers", ["WIR-041"], bad, [5, 0]), less("lower-charge-is-always-critical", ["WIR-005"], bad, ["5", "0"], ()),
        form("question-for-open-operations", ["WIR-055"], GOOD, question), form("question-since-and-after", ["WIR-055"], GOOD, question, since="2026-12-01T00:00:00Z", after=c),
        case("question-without-since", ["WIR-055"], bad, expected_type="wwap.open-operations", record=without(question, "since")),
        form("question-since-a-day-that-does-not-exist", ["WIR-008", "WIR-055"], bad, question, since="2026-02-30T00:00:00Z"), form("question-after-an-operation-key", ["WIR-055"], bad, question, after=ident("form")),
        form("list", ["WIR-055"], GOOD, reply), form("empty-list", ["WIR-055"], GOOD, reply, revocations=[], operations=[], other=[], balances=[]),
        form("operations-not-sorted", ["WIR-055"], bad, reply, operations=rows[::-1]), form("other-not-sorted", ["WIR-055"], bad, reply, other=others[::-1]),
        form("balances-not-sorted", ["WIR-055"], bad, reply, balances=reply["balances"][::-1]), form("two-balances-in-one-asset", ["WIR-055"], bad, reply, balances=[money(9), money(8)]),
        form("row-without-a-provider", ["WIR-055"], bad, reply, operations=[without(row, "provider")]), form("row-without-a-record-keeper", ["WIR-055"], bad, reply, operations=[without(row, "record_keeper")]),
        form("row-with-an-amount-that-names-no-asset", ["WIR-055"], bad, reply, operations=[{**row, "still_chargeable": "5"}]), form("row-of-a-refused-operation", ["WIR-055"], bad, reply, operations=[{**row, "state": "refused"}]),
        form("balance-of-nothing", ["WIR-055"], bad, reply, balances=[money(0)]), form("payment-that-was-booked", ["WIR-055"], GOOD, reply, other=[{"type": "wwap.payment", "digest": low, "open": money(0)}]),
        form("payment-from-outside-that-waits", ["WIR-055"], GOOD, reply, other=[{"type": "wwap.paid-in", "digest": low, "open": money(2000)}]),
        form("payment-taken-back-that-the-caller-still-owes", ["WIR-055"], GOOD, reply, other=[{"type": "wwap.paid-out", "digest": low, "open": money(1500)}]),
        form("paid-in", ["WIR-059"], GOOD, paid_in), form("paid-in-for-a-book", ["WIR-059"], GOOD, paid_in, book=c), form("paid-in-without-an-end", ["WIR-059"], GOOD, paid_in, reversible_until=None),
        form("paid-in-for-what-is-missing", ["WIR-059"], GOOD, paid_in, book=c, account="missing"), form("paid-in-for-another-book", ["WIR-059"], GOOD, paid_in, book=c, account="book:" + b),
        form("receipt-with-revision-zero", ["WIR-036"], bad, receipt, revision="0"),
        *(form("operation-with-revision-" + word, ["WIR-034"], expect, {"type": "wwap.operation", "version": 1, "operation_id": ident("form operation"), "operation_key": ident("form"), "issuer": c, "caller": a, "acceptance_digest": c, "state": "accepted",
                                                                         "recorded_at": "2026-12-22T10:01:00Z", "answer_digest": None, "receipt_digest": None, "code": None, "signatures": mark}, revision=number) for word, number, expect in (("one", "1", GOOD), ("zero", "0", bad))),
        form("paid-in-for-what-is-missing-without-a-book", ["WIR-059"], refused("BINDING_MISMATCH"), paid_in, account="missing"), form("paid-in-for-another-book-without-a-book", ["WIR-059"], refused("BINDING_MISMATCH"), paid_in, account="book:" + b),
        form("lost-outside-without-a-book", ["WIR-059"], refused("BINDING_MISMATCH"), paid_out, account="missing", **{"for": None}), form("paid-out-of-another-book-without-a-book", ["WIR-059"], refused("BINDING_MISMATCH"), paid_out, account="book:" + b),
        form("paid-in-without-a-rule", ["WIR-059"], bad, paid_in, rule=""), form("paid-in-nothing", ["WIR-004", "WIR-059"], bad, paid_in, amount=money(0)), form("paid-in-for-the-record-keeper", ["WIR-059"], bad, paid_in, account="own"),
        form("paid-in-with-an-unknown-member", ["WIR-059"], bad, paid_in, colour="blue"), dict(form("paid-in-without-the-member-book", ["WIR-059"], bad, paid_in), record=without(paid_in, "book")),
        named("name-without-a-reference", bad, "outside:bank-1"), named("name-with-an-empty-account", bad, "outside:/17"), named("reference-with-spaces-and-slashes", GOOD, "outside:bank-1/2027-03-01 / 17"),
        named("account-outside-with-65-characters", bad, "outside:" + "a" * 65 + "/17"),
        form("paid-out", ["WIR-059"], GOOD, paid_out), form("paid-out-nothing", ["WIR-004", "WIR-059"], bad, paid_out, amount=money(0)), form("lost-outside", ["WIR-059"], GOOD, paid_out, book=c, account="missing", **{"for": None}),
        form("lost-outside-from-the-account-of-somebody", ["WIR-059"], refused("BINDING_MISMATCH"), paid_out, **{"for": None}), form("what-is-missing-for-a-payment", ["WIR-059"], refused("BINDING_MISMATCH"), paid_out, book=c, account="missing"),
        until("new-delivery-time", ["WIR-057"], GOOD, "2026-12-22T11:25:20Z"), until("new-delivery-time-as-a-number", ["WIR-057"], bad, 600), until("new-delivery-time-is-never-critical", ["WIR-005"], bad, "2026-12-22T11:25:20Z", ["charge-until/1"]),
        case("record-of-262144-bytes", ["WIR-047"], GOOD, expected_type="wwap.lookup", record=dict(lookup, extensions={note: "~"}), fill={"replace": "~", "size": 262144}),
    ])


def identities():
    a0 = first("alice", 2, ["a1", "a2", "a3"], commitment(1, "b1"))
    a1 = later(a0, a0, 1, ["b1"], commitment(1, "c1"), ["b1", "a1", "a2"])
    a2 = later(a1, a0, 1, ["c1"], None, ["c1", "b1"], at="2026-12-20T00:00:00Z")
    bob = first("bob", 1, ["b-shared"], commitment(2, "b-shared", "b-second"))
    mixed = first("mixed", 1, ["m1", "future-m"], None)
    crowd = [f"future-{n}" for n in range(9)]
    gift = "urn:example:gift/1"
    a1_with = lambda signers=("b1", "a1", "a2"), keys="b1", following=commitment(1, "c1"), **more: later(a0, a0, 1, [keys], following, list(signers), **more)
    short = {"suite": FAST, "public_key": core.b64(bytes(range(31)))}
    short = {"key_id": core.key_id(FAST, bytes(range(31))), **short}
    # An identity that moves to a second digest algorithm: r1 names r0 again, r2 is the first record that uses the new algorithm
    r0 = first("rehash", 1, ["r-a"], commitment(1, "r-b"))
    again = lambda named: later(r0, r0, 1, ["r-b"], commitment(1, "r-c"), ["r-b", "r-a"], extensions={"rehash/1": {"algorithm": SECOND, "digests": [core.digest(named, SECOND)]}})
    r1 = again(r0)
    r2 = later(r1, r0, 1, ["r-c"], commitment(1, "r-d", algorithm=SECOND), ["r-c", "r-b"], at="2026-12-20T00:00:00Z", previous=core.digest(r1, SECOND))
    r3 = later(r2, r0, 1, ["r-d"], None, ["r-d", "r-c"], at="2026-12-21T00:00:00Z", previous=core.digest(r2, SECOND))
    records = {
        "r0": r0, "r1": r1, "r2": r2, "r3": r3, "r1-wrong-digest": again(bob),
        "a1-unknown-extension": a1_with(extensions={gift: "a box of tea"}, critical_extensions=[gift]), "a1-version-2": a1_with(version=2, shape="round"),
        "a1-version-2-wrong-previous": a1_with(version=2, shape="round", previous=core.digest(bob)), "a1-version-2-one-old-key": a1_with(["b1", "a1"], version=2, shape="round"),
        "a1-unknown-extension-one-old-key": a1_with(["b1", "a1"], extensions={gift: "a box of tea"}, critical_extensions=[gift]),
        "a1-unknown-digest": a1_with(following={"keys_digest": "future-512:" + "0f" * 64, "threshold": 1}), "a1-thief-with-an-unknown-extension": a1_with(["a1", "a2"], "a1", extensions={gift: "a box of tea"}, critical_extensions=[gift]),
        "a1-without-identity": a1_with(identity=None), "a1-without-previous": a1_with(previous=None), "a0-with-identity": sign(dict(a0, identity=core.digest(bob)), "a1", "a2"),
        "a0-short-key": sign(dict(a0, keys=sorted([*a0["keys"], short], key=lambda e: e["key_id"])), "a1", "a2"),
        "crowd-8": first("crowd", 8, crowd, commitment(8, *crowd)), "crowd-9": first("crowd", 9, crowd, commitment(8, *crowd)), "a0": a0, "a1": a1, "a2": a2, "a1-fork": later(a0, a0, 1, ["b1"], commitment(1, "d1"), ["b1", "a1", "a2"]),
        "a1-other-signers": later(a0, a0, 1, ["b1"], commitment(1, "c1"), ["b1", "a2", "a3"]),
        "a1-thief": later(a0, a0, 1, ["a1"], commitment(1, "d1"), ["a1", "a2"]),
        "a1-old-keys-only": later(a0, a0, 1, ["b1"], commitment(1, "c1"), ["a1", "a2"]),
        "a1-new-keys-only": later(a0, a0, 1, ["b1"], commitment(1, "d1"), ["b1"]),
        "a1-one-old-key": later(a0, a0, 1, ["b1"], commitment(1, "c1"), ["b1", "a1"]),
        "a1-wrong-previous": later(a0, a0, 1, ["b1"], commitment(1, "c1"), ["b1", "a1", "a2"], previous=core.digest(bob)),
        "a1-wrong-identity": later(a0, bob, 1, ["b1"], commitment(1, "c1"), ["b1", "a1", "a2"]),
        "a1-earlier": later(a0, a0, 1, ["b1"], commitment(1, "c1"), ["b1", "a1", "a2"], at="2026-11-30T23:59:59Z"),
        "a3-after-end": later(a2, a0, 1, ["d1"], None, ["d1", "c1"], at="2026-12-21T00:00:00Z"),
        "a0-one-signature": sign(a0, "a1"), "a0-same-key-twice": sign(a0, "a1", "a1"), "a0-three-signatures": sign(a0, "a1", "a2", "a3"),
        "a0-and-a-stranger": sign(a0, "a1", "a2", "d1"), "a0-changed": dict(a0, issued_at="2026-12-02T00:00:00Z"),
        "a0-wrong-key-name": sign(dict(a0, keys=[dict(e, key_id="k" + "0" * 32) if i == 0 else e for i, e in enumerate(a0["keys"])]), "a1", "a2"),
        "a0-unsorted": sign(dict(a0, keys=a0["keys"][::-1]), "a1", "a2"), "a0-extra-member": sign(dict(a0, note="hello"), "a1", "a2"),
        "a0-threshold-too-high": sign(dict(a0, threshold=4), "a1", "a2", "a3"),
        "bob-0": bob, "bob-1": later(bob, bob, 2, ["b-shared", "b-second"], None, ["b-shared", "b-second"]),
        "bob-1-lower-threshold": later(bob, bob, 1, ["b-shared", "b-second"], None, ["b-shared", "b-second"]),
        "mixed-known-suite": mixed, "mixed-both-suites": sign(mixed, "m1", "future-m"), "mixed-unknown-suite": sign(mixed, "future-m"),
    }
    settle()
    records["a0-one-bad-signature"] = spoiled(records["a0-three-signatures"], 2)
    state = lambda r, start=a0: {"identity": core.digest(start), "sequence": r["sequence"], "key_ids": sorted(k["key_id"] for k in r["keys"]), "threshold": r["threshold"]}
    c = lambda name, rules, expect, chain, **more: case(name, rules, expect, identity_records=chain, **more)
    no, unsigned, unlinked = refused("NOT_AUTHORIZED"), refused("SIGNATURE_INVALID"), refused("BINDING_MISMATCH")
    OLD = {"retired": ["shake256-512"], **BOTH}
    write("identities", "Identity records in order. The result is the current key set or a refusal. confirmed lists records that the verifier had accepted before. "
          "algorithms names the digest algorithms that it implements, and is left out when it is shake256-512 alone. retired names the algorithms and suites that it accepts no longer, "
          "and recorded lists the records whose digests it had noted before that.", [
        c("first-record", ["WIR-017", "WIR-018"], state(a0), ["a0"]), c("one-change", ["WIR-019"], state(a1), ["a0", "a1"]),
        c("last-change", ["WIR-017", "WIR-019"], state(a2), ["a0", "a1", "a2"]), c("more-signatures-than-needed", ["WIR-017"], state(a0), ["a0-three-signatures"]),
        c("key-in-both-sets", ["WIR-019"], state(records["bob-1"], bob), ["bob-0", "bob-1"]),
        c("thresholds-add-up-to-16", ["WIR-017"], refused("UNSUPPORTED_SUITE"), ["crowd-8"]), c("thresholds-above-16", ["WIR-017"], refused("MALFORMED"), ["crowd-9"]),
        c("change-after-the-end", ["WIR-017"], no, ["a0", "a1", "a2", "a3-after-end"]), c("stolen-current-keys-cannot-replace", ["WIR-019"], no, ["a0", "a1-thief"]),
        c("threshold-not-as-committed", ["WIR-019"], no, ["bob-0", "bob-1-lower-threshold"]),
        c("change-signed-by-old-keys-only", ["WIR-019"], unsigned, ["a0", "a1-old-keys-only"]), c("change-signed-by-new-keys-only", ["WIR-019"], unsigned, ["a0", "a1-new-keys-only"]),
        c("change-signed-below-the-old-threshold", ["WIR-019"], unsigned, ["a0", "a1-one-old-key"]),
        c("missing-record", ["WIR-019"], unlinked, ["a0", "a2"]), c("no-first-record", ["WIR-017"], unlinked, ["a1"]), c("wrong-previous", ["WIR-019"], unlinked, ["a0", "a1-wrong-previous"]),
        c("wrong-identity", ["WIR-019"], unlinked, ["a0", "a1-wrong-identity"]), c("issued-before-the-record-it-follows", ["WIR-017"], unlinked, ["a0", "a1-earlier"]),
        c("threshold-not-met", ["WIR-017"], unsigned, ["a0-one-signature"]), c("one-key-counts-once", ["WIR-016"], unsigned, ["a0-same-key-twice"]),
        c("one-bad-signature", ["WIR-016"], unsigned, ["a0-one-bad-signature"]), c("signature-by-a-stranger", ["WIR-016"], unsigned, ["a0-and-a-stranger"]),
        c("changed-record", ["WIR-011"], unsigned, ["a0-changed"]), c("wrong-key-name", ["WIR-015"], refused("MALFORMED"), ["a0-wrong-key-name"]),
        c("keys-not-sorted", ["WIR-017"], refused("MALFORMED"), ["a0-unsorted"]), c("unknown-member", ["WIR-004"], refused("MALFORMED"), ["a0-extra-member"]),
        c("threshold-above-the-keys", ["WIR-017"], refused("MALFORMED"), ["a0-threshold-too-high"]),
        c("known-suite-is-enough", ["WIR-016"], state(mixed, mixed), ["mixed-known-suite"]), c("unknown-suite-is-skipped", ["WIR-016"], state(mixed, mixed), ["mixed-both-suites"]),
        c("only-an-unknown-suite", ["WIR-016"], refused("UNSUPPORTED_SUITE"), ["mixed-unknown-suite"]),
        c("fork", ["WIR-020"], refused("IDENTITY_FORKED"), ["a0", "a1-fork"], confirmed=["a0", "a1"]), c("other-signers-are-no-fork", ["WIR-020"], state(a1), ["a0", "a1-other-signers"], confirmed=["a0", "a1"]),
        c("older-than-confirmed", ["WIR-021", "WIR-024"], state(a1), ["a0"], confirmed=["a0", "a1"]), c("same-as-confirmed", ["WIR-021"], state(a1), ["a0", "a1"], confirmed=["a0", "a1"]),
        c("only-the-new-record", ["WIR-024"], state(a1), ["a1"], confirmed=["a0"]), c("nothing-new", ["WIR-024"], state(a1), [], confirmed=["a0", "a1"]),
        c("starts-with-a-confirmed-record", ["WIR-024"], state(a2), ["a1", "a2"], confirmed=["a0", "a1"]), c("starts-two-above-the-confirmed", ["WIR-024"], unlinked, ["a2"], confirmed=["a0"]),
        c("both-sides-of-a-fork", ["WIR-020", "WIR-024"], refused("IDENTITY_FORKED"), ["a0", "a1", "a1-fork"]),
        c("later-record-without-identity", ["WIR-017", "WIR-019"], unlinked, ["a0", "a1-without-identity"]), c("later-record-without-previous", ["WIR-017", "WIR-019"], unlinked, ["a0", "a1-without-previous"]),
        c("first-record-with-identity", ["WIR-017"], unlinked, ["a0-with-identity"]), c("key-of-the-wrong-length", ["WIR-014"], refused("MALFORMED"), ["a0-short-key"]),
        c("change-with-an-unknown-critical-extension", ["WIR-019"], refused("UNSUPPORTED_CRITICAL"), ["a0", "a1-unknown-extension"]), c("change-in-an-unknown-version", ["WIR-019"], refused("UNSUPPORTED_RECORD"), ["a0", "a1-version-2"]),
        c("change-in-an-unknown-version-with-a-wrong-link", ["WIR-019"], unlinked, ["a0", "a1-version-2-wrong-previous"]), c("change-in-an-unknown-version-below-the-old-threshold", ["WIR-019"], unsigned, ["a0", "a1-version-2-one-old-key"]),
        c("change-with-an-unknown-critical-extension-below-the-old-threshold", ["WIR-019"], unsigned, ["a0", "a1-unknown-extension-one-old-key"]),
        c("change-with-an-unknown-digest", ["WIR-013", "WIR-019"], refused("UNSUPPORTED_SUITE"), ["a0", "a1-unknown-digest"]), c("unknown-critical-extension-and-keys-without-a-commitment", ["WIR-019"], no, ["a0", "a1-thief-with-an-unknown-extension"]),
        c("rehash-and-the-records-after-it", ["WIR-013", "WIR-052"], state(r3, r0), ["r0", "r1", "r2", "r3"], **BOTH), c("rehash-with-a-wrong-digest", ["WIR-052"], unlinked, ["r0", "r1-wrong-digest"], **BOTH),
        c("rehash-for-a-reader-without-the-new-algorithm", ["WIR-013", "WIR-052"], state(r1, r0), ["r0", "r1"]), c("after-the-rehash-for-a-reader-without-the-new-algorithm", ["WIR-013", "WIR-019", "WIR-052"], refused("UNSUPPORTED_SUITE"), ["r0", "r1", "r2"]),
        c("retired-digest-and-the-records-were-noted-before", ["WIR-051", "WIR-052"], state(r3, r0), ["r0", "r1", "r2", "r3"], recorded=["r1", "r2"], **OLD), c("retired-digest-and-the-identity-was-confirmed-before", ["WIR-051", "WIR-052"], state(r3, r0), ["r3"], confirmed=["r0", "r1", "r2"], **OLD),
        c("first-met-after-the-digest-was-retired", ["WIR-051", "WIR-052"], refused("UNSUPPORTED_SUITE"), ["r0", "r1", "r2", "r3"], **OLD), c("only-the-rehash-was-noted-before", ["WIR-051", "WIR-052"], refused("UNSUPPORTED_SUITE"), ["r0", "r1", "r2", "r3"], recorded=["r1"], **OLD),
        c("retired-suite-and-the-records-were-noted-before", ["WIR-051"], state(a1), ["a0", "a1"], recorded=["a0", "a1"], retired=[FAST]), c("retired-suite-and-the-newest-record-came-later", ["WIR-051"], refused("UNSUPPORTED_SUITE"), ["a0", "a1"], recorded=["a0"], retired=[FAST]),
    ], records)


def memories():
    """What a verifier keeps about one identity. The delegations and revocations show only the members that the rules use."""
    day = lambda text: f"{text}T00:00:00Z" if "T" not in text else text + "Z"
    key = lambda name, ends, sequence="0": {"delegation_id": name, "identity_sequence": sequence, "expires_at": day(ends)}
    stop = lambda name, *ids, sequence="0": {"digest": name, "identity_sequence": sequence, "delegation_ids": list(ids)}
    step = lambda do, at, expect, **more: {"do": do, "at": day(at), **more, "expect": expect}
    kept = lambda time, *stops, sequence="0": {"sequence": sequence, "revocations": sorted(stops), "time": time and day(time)}
    receive = lambda at, expect, **more: step("receive", at, expect, **{k: day(v) if k in ("asked_at", "issued_at") else v for k, v in more.items()})
    use = lambda at, expect, name="phone", recent=86400, **more: step("use", at, expect, delegation_id=name, recent_seconds=recent, **more)
    spends = lambda at, expect, name="phone": use(at, expect, name, spend=True)
    tidy = lambda at, expect: step("tidy", at, expect)
    case = lambda name, rules, *steps, room=2: {"id": name, "requirements": rules, "room": room, "steps": list(steps)}
    fresh, late = {"report": "current"}, lambda time: {"report": "as-of", "time": day(time)}
    begin = receive("2027-01-01", kept("2027-01-01"), sequence="0", delegations=[key("phone", "2027-06-01"), key("tablet", "2027-02-01"), key("desk", "2027-03-01")])
    two = receive("2027-01-02", kept("2027-01-01", "stop-1"), revocations=[stop("stop-1", "tablet", "desk")])
    write("memories", "One verifier tracks one identity, with room for this many revocations. All incoming records have been verified. A statement never supplies a missing delegation. "
          "Return one object per step. After receive, tidy or lose return only sequence (highest retained sequence as a decimal string), revocations (array of retained digests sorted by digest) "
          "and time (the instant from which the age of the information counts). When the identity is forgotten, sequence and time are null and revocations is empty. "
          "After lose, report what remains and remember that newer records may be missing. "
          'For use, report on the delegation at this instant under WIR-023. With spend the statement is an acceptance with a price. '
          'Return {"report": "current"}, {"report": "as-of", "time": T} with T as above, or {"error": "CODE"} for a refusal. '
          "The exercise omits internal state such as the highest sequence for which a revocation found no room. WIR-021 still requires the verifier to keep it.", [
        case("current-until-the-policy-asks-for-something-newer", ["WIR-023"], begin, use("2027-01-02", fresh), use("2027-01-02T00:00:01", late("2027-01-01"))),
        case("an-old-revocation-of-another-key-makes-nothing-current", ["WIR-023"], begin, receive("2027-01-05", kept("2027-01-01", "stop-1"), revocations=[stop("stop-1", "tablet")]), use("2027-01-05", late("2027-01-01"))),
        case("a-newer-identity-record-that-nobody-asked-for-makes-nothing-current", ["WIR-023"], begin, receive("2027-01-05", kept("2027-01-01", sequence="1"), sequence="1", keeps=["phone"]), use("2027-01-05", late("2027-01-01"))),
        case("an-answer-counts-from-its-question", ["WIR-023"], begin, receive("2027-01-05", kept("2027-01-04"), asked_at="2027-01-04"), use("2027-01-05", fresh), use("2027-01-05T00:00:01", late("2027-01-04"))),
        case("after-a-loss-the-verifier-has-to-ask", ["WIR-021", "WIR-023"], begin, step("lose", "2027-01-01T06:00:00", kept("2027-01-01")), use("2027-01-01T07:00:00", late("2027-01-01")), spends("2027-01-01T07:00:00", refused("BUSY")),
             receive("2027-01-01T07:00:01", kept("2027-01-01T06:00:00"), asked_at="2027-01-01T06:00:00"),
             use("2027-01-01T07:00:01", late("2027-01-01T06:00:00")), spends("2027-01-01T07:00:01", refused("BUSY")),
             receive("2027-01-01T08:00:00", kept("2027-01-01T07:30:00"), asked_at="2027-01-01T07:30:00"), use("2027-01-01T08:00:00", fresh), spends("2027-01-01T08:00:00", fresh)),
        case("the-code-does-not-depend-on-a-forgotten-revocation", ["WIR-022"], begin, two, use("2027-02-01", refused("NOT_CURRENT"), "tablet"), use("2027-02-01", refused("NOT_AUTHORIZED"), "desk"), use("2027-03-01", refused("NOT_CURRENT"), "desk"),
             tidy("2027-03-01", kept("2027-01-01")), use("2027-03-01", refused("NOT_CURRENT"), "desk")),
        case("a-record-dated-after-the-loss-shows-nothing", ["WIR-009", "WIR-021"], begin, step("lose", "2027-01-01T06:00:00", kept("2027-01-01")),
             receive("2027-01-01T06:00:01", kept("2027-01-01", sequence="1"), sequence="1", keeps=["phone"], issued_at="2027-01-01T06:05:00"), use("2027-01-01T06:00:02", late("2027-01-01"))),
        case("an-answer-to-a-question-from-before-the-loss-shows-nothing", ["WIR-021"], begin, step("lose", "2027-01-01T06:00:00", kept("2027-01-01")),
             receive("2027-01-01T06:00:01", kept("2027-01-01T05:59:59"), asked_at="2027-01-01T05:59:59"), use("2027-01-01T06:00:02", late("2027-01-01T05:59:59"))),
        case("a-revocation-stays-while-one-of-its-delegations-lasts", ["WIR-021"], begin, two, tidy("2027-02-28T23:59:59", kept("2027-01-01", "stop-1")), tidy("2027-03-01", kept("2027-01-01")), use("2027-03-01", refused("NOT_CURRENT"), "desk")),
        case("a-revocation-of-an-unknown-delegation-stays", ["WIR-021"], begin, receive("2027-01-02", kept("2027-01-01", "stop-1"), revocations=[stop("stop-1", "car", "tablet")]), tidy("2028-01-01", kept("2027-01-01", "stop-1")),
             receive("2028-01-02", kept("2027-01-01", "stop-1"), delegations=[key("car", "2028-02-01")]), use("2028-01-02", refused("NOT_AUTHORIZED"), "car")),
        case("a-newer-identity-record-ends-the-revocations-too", ["WIR-021"], begin, two, receive("2027-01-03", kept("2027-01-01", sequence="1"), sequence="1", delegations=[key("phone-2", "2027-06-01", "1")]), use("2027-01-03", refused("NOT_AUTHORIZED"))),
        case("the-revocation-of-a-kept-delegation-stays", ["WIR-021", "WIR-023"], begin, two, receive("2027-01-03", kept("2027-01-01", "stop-1", sequence="1"), sequence="1", keeps=["desk"]), use("2027-01-03", refused("NOT_AUTHORIZED"), "desk")),
        case("no-room-for-one-more-revocation", ["WIR-021"], begin, two, use("2027-01-02", fresh), receive("2027-01-02T01:00:00", kept("2027-01-01", "stop-1"), revocations=[stop("stop-2", "car")]),
             receive("2027-01-02T02:00:00", kept("2027-01-02T02:00:00", "stop-1"), asked_at="2027-01-02T02:00:00"), use("2027-01-02T02:00:00", late("2027-01-02T02:00:00")), spends("2027-01-02T02:00:00", refused("NOT_AUTHORIZED")),
             receive("2027-01-02T03:00:00", kept("2027-01-02T02:00:00", sequence="1"), sequence="1", delegations=[key("phone-2", "2027-06-01", "1")]), use("2027-01-02T03:00:00", fresh, "phone-2"), room=1),
        case("a-kept-delegation-stays-stopped-when-a-revocation-found-no-room", ["WIR-021", "WIR-023"], begin, two, receive("2027-01-02T01:00:00", kept("2027-01-01", "stop-1"), revocations=[stop("stop-2", "phone")]),
             receive("2027-01-02T03:00:00", kept("2027-01-02T03:00:00", sequence="1"), sequence="1", keeps=["phone"], asked_at="2027-01-02T03:00:00", delegations=[key("phone-2", "2027-06-01", "1")]),
             use("2027-01-02T04:00:00", late("2027-01-02T03:00:00")), spends("2027-01-02T04:00:00", refused("NOT_AUTHORIZED")), spends("2027-01-02T04:00:00", fresh, "phone-2"), room=1),
        case("a-revocation-without-room-stops-no-delegation-of-a-newer-identity-record", ["WIR-021", "WIR-023"], begin, two,
             receive("2027-01-02T01:00:00", kept("2027-01-02T01:00:00", "stop-1", sequence="1"), sequence="1", keeps=["desk", "phone"], asked_at="2027-01-02T01:00:00", delegations=[key("phone-2", "2027-06-01", "1")]),
             receive("2027-01-02T02:00:00", kept("2027-01-02T01:00:00", "stop-1", sequence="1"), revocations=[stop("stop-2", "phone")]),
             spends("2027-01-02T03:00:00", refused("NOT_AUTHORIZED")), spends("2027-01-02T03:00:00", fresh, "phone-2"), room=1),
        case("no-room-comes-before-a-loss", ["WIR-021"], begin, two, receive("2027-01-02T01:00:00", kept("2027-01-01", "stop-1"), revocations=[stop("stop-2", "car")]),
             step("lose", "2027-01-02T02:00:00", kept("2027-01-01", "stop-1")), spends("2027-01-02T03:00:00", refused("NOT_AUTHORIZED")), room=1),
        case("the-highest-sequence-of-two-revocations-without-room-counts", ["WIR-021"], receive("2027-01-01", kept("2027-01-01"), sequence="0", delegations=[key("old", "2027-12-01")]),
             receive("2027-01-02", kept("2027-01-01", sequence="1"), sequence="1", keeps=["old"], delegations=[key("desk", "2027-12-01", "1"), key("stolen", "2027-12-01", "1")]),
             receive("2027-01-03", kept("2027-01-01", "stop-1", sequence="1"), revocations=[stop("stop-1", "desk", sequence="1")]),
             receive("2027-01-04", kept("2027-01-01", "stop-1", sequence="1"), revocations=[stop("stop-2", "stolen", sequence="1")]),
             receive("2027-01-05", kept("2027-01-05", "stop-1", sequence="1"), revocations=[stop("stop-old", "old")], asked_at="2027-01-05"),
             spends("2027-01-05T01:00:00", refused("NOT_AUTHORIZED"), "stolen"), room=1),
        case("a-revocation-of-a-kept-delegation-that-comes-later-stays", ["WIR-021", "WIR-023"], receive("2027-01-01", kept("2027-01-01"), sequence="0", delegations=[key("desk", "2027-12-01")]),
             receive("2027-01-03", kept("2027-01-01", sequence="1"), sequence="1", keeps=["car", "desk"]), receive("2027-01-04", kept("2027-01-04", "stop-car", sequence="1"), revocations=[stop("stop-car", "car")], asked_at="2027-01-04"),
             tidy("2027-01-04T00:30:00", kept("2027-01-04", "stop-car", sequence="1")), receive("2027-01-05", kept("2027-01-05", "stop-car", sequence="1"), delegations=[key("car", "2027-12-01")], asked_at="2027-01-05"),
             spends("2027-01-05T01:00:00", refused("NOT_AUTHORIZED"), "car"), spends("2027-01-05T01:00:00", fresh, "desk")),
        case("a-missing-revocation-stops-a-kept-delegation-that-comes-later", ["WIR-021", "WIR-023"], receive("2027-01-01", kept("2027-01-01"), sequence="0", delegations=[key("desk", "2027-12-01")]),
             receive("2027-01-02", kept("2027-01-01", "stop-1"), revocations=[stop("stop-1", "desk")]), receive("2027-01-03", kept("2027-01-01", "stop-1", sequence="1"), sequence="1", keeps=["car", "desk"]),
             receive("2027-01-04", kept("2027-01-04", "stop-1", sequence="1"), revocations=[stop("stop-car", "car")], asked_at="2027-01-04"),
             receive("2027-01-05", kept("2027-01-05", "stop-1", sequence="1"), delegations=[key("car", "2027-12-01")], asked_at="2027-01-05"), spends("2027-01-05T01:00:00", refused("NOT_AUTHORIZED"), "car"), room=1),
        case("a-kept-delegation-that-comes-after-the-key-change-counts", ["WIR-023"], receive("2027-01-01", kept("2027-01-01"), sequence="0", delegations=[key("desk", "2027-12-01")]),
             receive("2027-01-03", kept("2027-01-01", sequence="1"), sequence="1", keeps=["car", "desk"]), receive("2027-01-05", kept("2027-01-05", sequence="1"), delegations=[key("car", "2027-12-01")], asked_at="2027-01-05"),
             spends("2027-01-05T01:00:00", fresh, "car")),
        case("replaced-keys-cannot-fill-the-room", ["WIR-021"], receive("2027-01-01", kept("2027-01-01"), sequence="0", delegations=[key("desk", "2027-12-01")]),
             receive("2027-01-02", kept("2027-01-01", sequence="1"), sequence="1", keeps=["desk"], delegations=[key("honest", "2027-12-01", "1"), key("stolen", "2027-12-01", "1")]),
             receive("2027-01-03", kept("2027-01-01", "thief-1", sequence="1"), revocations=[stop("thief-1", "desk"), stop("thief-2", "desk"), stop("thief-3", "desk")]),
             receive("2027-01-04", kept("2027-01-04", "stop-stolen", "thief-1", sequence="1"), revocations=[stop("stop-stolen", "stolen", sequence="1")], asked_at="2027-01-04"),
             spends("2027-01-04T01:00:00", fresh, "honest"), spends("2027-01-04T01:00:00", refused("NOT_AUTHORIZED"), "stolen")),
        case("a-revocation-with-a-higher-sequence-is-kept-beside-the-earlier-one", ["WIR-021", "WIR-023"], receive("2027-01-01", kept("2027-01-01"), sequence="0", delegations=[key("desk", "2027-12-01")]),
             receive("2027-01-02", kept("2027-01-01", sequence="1"), sequence="1", keeps=["desk"]),
             receive("2027-01-03", kept("2027-01-01", "stop-1", sequence="1"), revocations=[stop("stop-1", "desk")]),
             receive("2027-01-04", kept("2027-01-01", "stop-1", "stop-2", sequence="1"), revocations=[stop("stop-2", "desk", sequence="1")])),
        case("an-ended-revocation-makes-room", ["WIR-021"], begin, receive("2027-01-02", kept("2027-01-01", "stop-1"), revocations=[stop("stop-1", "tablet")]), receive("2027-02-01", kept("2027-01-01", "stop-2"), revocations=[stop("stop-2", "desk")]),
             use("2027-02-01", fresh, recent=31 * 86400), room=1),
        case("the-highest-sequence-is-forgotten-after-400-days", ["WIR-021"], receive("2027-01-01", kept("2027-01-01", sequence="3"), sequence="3", delegations=[key("phone", "2027-02-01", "3")]), tidy("2027-02-01", kept("2027-01-01", sequence="3")),
             tidy("2028-03-06T23:59:59", kept("2027-01-01", sequence="3")), tidy("2028-03-07", kept(None, sequence=None)), receive("2028-03-08", kept("2028-03-08", sequence="2"), sequence="2")),
        case("business-in-between-keeps-the-sequence", ["WIR-021"], receive("2027-01-01", kept("2027-01-01", sequence="3"), sequence="3"), use("2027-12-01", refused("SIGNATURE_INVALID")), tidy("2028-02-05", kept("2027-01-01", sequence="3"))),
    ])
    gift = "urn:example:gift/1"
    short = lambda kind, with_it=False, **members: {"type": "wwap." + kind, "version": 1, **members, **({"critical_extensions": [gift]} if with_it else {})}
    order = lambda with_it=False: short("order", with_it, issuer="seller", caller="buyer")
    sold = lambda with_it=False, what=None: short("quote", with_it, issuer="seller", caller="buyer", request_digest=core.raw_digest(b"request"), extensions={"order/1": {"order_digest": core.digest(what or order())}})
    accepted = lambda what, with_it=False: short("acceptance", with_it, caller="buyer", audience="seller", quote_digest=core.digest(what))
    booked = lambda what, with_it=False: short("receipt", with_it, issuer="bank", acceptance_digest=core.digest(what))

    def case(name, expect, in_quote, in_acceptance, in_record, record=booked):
        quote = sold(in_quote)
        acceptance = accepted(quote, in_acceptance)
        return {"id": name, "requirements": ["WIR-005"], "extension": gift, "quote": quote, "acceptance": acceptance, "record": record(acceptance, in_record), "expect": expect}

    several = lambda acceptance, with_it: short("open-operations-list", with_it, issuer="bank", caller="buyer", operations=[{"acceptance_digest": core.digest(acceptance)}])
    another = lambda acceptance, with_it: short("receipt", with_it, issuer="bank", acceptance_digest=core.raw_digest(b"another acceptance"))
    known = (
        "These shortened records have already passed structural and signature checks. "
        "For this exercise a name in critical_extensions means the record carries that extension. "
        "Compute references over the shortened records as given (WIR-011 and WIR-012)."
    )
    write("reaches", 'Given a quote, its acceptance and another record, return the JSON string "purchase" '
          'if the extension applies to that record through the purchase, "record" if it applies only '
          'through the record itself, or "nothing" if neither applies. ' + known, [
        case("quote-and-acceptance", "purchase", True, True, False), case("only-the-quote", "purchase", True, False, False), case("only-the-acceptance", "purchase", False, True, False),
        case("only-the-other-record", "record", False, False, True), case("no-record", "nothing", False, False, False),
        case("a-list-of-open-operations-is-no-record-of-the-purchase", "nothing", True, True, False, several), case("the-list-itself-carries-it", "record", True, True, True, several),
        case("a-record-of-another-purchase", "nothing", True, True, False, another),
    ])

    def case(name, expect, loses, signed=(), quote=None, acceptance=None):
        quote = quote or sold(True)
        return {"id": name, "requirements": ["WIR-005"], "extension": gift, "quote": quote, "acceptance": acceptance or accepted(quote), "signed": list(signed), "loses": loses, "expect": {"allowed": True} if expect else {"allowed": False, "error": "NOT_AUTHORIZED"}}

    consent = lambda what, with_it=False: short("order-consent", with_it, issuer="author", order_digest=core.digest(what))
    earlier = short("order", issuer="seller", caller="buyer", order_id="earlier")
    late = accepted(sold(), True)
    write("agreements", 'Decide whether the extension can replace rules in this purchase. '
          'loses lists everyone who loses money, a right or a protection, or takes on a duty. '
          'signed supplies other signed records to check for consent. Check that they concern this purchase. '
          'The caller signs the acceptance. The issuer signs the other records. '
          'The quote names its order through extensions["order/1"].order_digest. '
          'Return {"allowed":true} for consent or {"allowed":false,"error":"NOT_AUTHORIZED"} otherwise. '
          + known, [
        case("a-payee-gets-less-and-has-signed-nothing", False, ["author"]), case("a-payee-gets-more", True, []),
        case("the-payee-consents-with-the-extension", True, ["author"], [consent(order(), True)]), case("the-payee-consents-to-an-order-with-the-extension", True, ["author"], [order(True), consent(order(True))], sold(True, order(True))),
        case("the-payee-consents-to-an-order-without-it", False, ["author"], [order(), consent(order())]), case("the-payee-agreed-in-an-earlier-purchase", False, ["author"], [consent(earlier, True)]),
        case("the-buyer-accepts-a-quote-with-the-extension", True, ["buyer"]), case("only-the-acceptance-has-it-and-the-seller-has-signed-nothing-since", False, ["seller"], quote=sold(), acceptance=late),
        case("only-the-acceptance-has-it-and-the-seller-records-it", True, ["seller"], [short("operation", issuer="seller", acceptance_digest=core.digest(late))], sold(), late),
        case("one-of-two-has-not-agreed", False, ["author", "buyer"]),
    ])


def exchange():
    caller = first("caller", 1, ["caller-root"], commitment(1, "caller-next"))
    provider = first("provider", 1, ["provider-root"], commitment(1, "provider-next"))
    source = first("source", 1, ["source-root"], None)
    pair = first("pair", 2, ["pair-1", "pair-2", "pair-3"], None)
    keeper = first("keeper", 1, ["keeper-root"], None)
    me, them, author, bank = (core.digest(x) for x in (caller, provider, source, keeper))

    def delegate(owner, root, name, purposes, limits=(), sequence="0", start="2026-12-01T00:00:00Z", end="2027-06-01T00:00:00Z", label=None):
        return sign({"type": "wwap.delegation", "version": 1, "delegation_id": ident("delegation " + (label or name)), "identity": owner,
                     "identity_sequence": sequence, "key": key(name)["entry"], "purposes": sorted(purposes), "limits": list(limits),
                     "not_before": start, "expires_at": end}, *([root] if isinstance(root, str) else root))

    def allow(each, total, keeper=None):
        return [{"asset_id": "fiat:EUR", "exponent": 6, "record_keeper": keeper, "max_per_operation": str(each), "max_total": str(total)}]

    limit = allow(2500000, 20000000)
    agent = delegate(me, "caller-root", "caller-agent", ["ask", "spend"], limit)
    thief = delegate(me, "caller-root", "caller-thief", ["ask", "spend"], limit, label="caller-agent")
    small = delegate(me, "caller-root", "caller-small", ["ask", "spend"], allow(2500000, 3000000))
    desk = delegate(them, "provider-root", "provider-desk", ["offer", "record-payment", "serve"])
    stop = {"type": "wwap.revocation", "version": 1, "identity": me, "identity_sequence": "0", "delegation_ids": [agent["delegation_id"]],
            "effective_at": "2026-12-22T12:00:00Z", "reason": "The computer was lost"}
    change = lambda **more: later(caller, caller, 1, ["caller-next"], None, ["caller-next", "caller-root"], **more)
    keep = lambda item: change(extensions={"keep-delegations/1": [core.digest(item)]}, critical_extensions=["keep-delegations/1"])
    question = "Which wall in the attached survey can carry the new beam?".encode()
    ask = {"type": "wwap.request", "version": 1, "request_id": ident("request"), "caller": me, "audience": them, "service_id": "survey-check",
           "input": {"media_type": "text/plain; charset=utf-8", "size": str(len(question)), "digest": core.raw_digest(question)},
           "usage": ["read", "use-internally"], "payment": [], "required_profiles": ["wwap:provider/1"], "optional_profiles": [],
           "issued_at": "2026-12-22T10:00:00Z", "expires_at": "2026-12-22T11:00:00Z"}
    request = sign(ask, "caller-agent")
    offer = {"type": "wwap.quote", "version": 1, "quote_id": ident("quote"), "issuer": them, "caller": me, "request_digest": core.digest(request),
             "service_id": "survey-check",
             "terms": {"rights": ["read", "remember", "use-internally"], "deliver_within_seconds": 600, "retain_seconds": 2592000,
                       "refund": "full-if-undelivered", "documents": [], "payees": [{"identity": them, "role": "provider", "amount": "1700000"},
                                                                    {"identity": author, "role": "source", "amount": "300000"}]},
             "price": money(2000000), "rail": "prepaid", "record_keeper": them, "selected_profiles": ["wwap:provider/1"],
             "issued_at": "2026-12-22T10:00:05Z", "expires_at": "2026-12-22T10:10:05Z"}
    quote = sign(offer, "provider-desk")
    other_quote = lambda label, **changes: sign(dict(offer, quote_id=ident(label), **changes), "provider-desk")
    terms = lambda **changes: dict(offer["terms"], **changes)
    free = other_quote("free", price=money(0), rail="none", terms=terms(payees=[]))
    second, for_author = other_quote("second"), other_quote("author", caller=author)
    cents = other_quote("cents", price=dict(money(200), exponent=2), terms=terms(payees=[{"identity": them, "role": "provider", "amount": "200"}]))
    mover = first("mover", 1, ["mover-1"], commitment(2, "mover-2", "future-mover"))
    trio = first("trio", 2, ["trio-1", "trio-2", "future-trio"], commitment(1, "trio-next"))
    other = "urn:example:gift/1"
    strange = {"extensions": {other: "a box of tea"}, "critical_extensions": [other]}
    follow = lambda signers, keys="caller-next", following=None, **more: later(caller, caller, 1, [keys], following, list(signers), **more)
    both_sets = ("caller-next", "caller-root")
    by_bank = {"rail": "clearing", "record_keeper": bank}
    kept_apart, gift = other_quote("kept apart", **by_bank), "urn:example:gift/1"
    kept_too = other_quote("kept apart too", **by_bank)
    with_gift = other_quote("gift", **by_bank, extensions={gift: "a box of tea"}, critical_extensions=[gift])
    pays_by_bank = sign(dict(ask, payment=[by_bank]), "caller-agent")
    three_ways = sign(dict(ask, payment=[dict(by_bank, record_keeper=author), {"rail": "urn:example:shells/1", "record_keeper": bank}, {"rail": "prepaid", "record_keeper": them}]), "caller-agent")
    part = lambda name, payee, role, amount, event: {"slice_id": name, "payee": payee, "role": role, "amount": str(amount), "event": event, "event_by": me,
                                                     "deadline": "2027-02-01T00:00:00Z", "if_silent": "return", "depends_on": []}
    goods = b"One oak table, 200 by 90 cm"
    order = sign({"type": "wwap.order", "version": 1, "order_id": ident("order"), "issuer": them, "caller": me, "price": money(2000000), **by_bank,
                  "goods": {"media_type": "text/plain", "size": str(len(goods)), "digest": core.raw_digest(goods)},
                  "slices": [part("design", author, "designer", 300000, "used"), part("table", them, "maker", 1700000, "delivered")],
                  "confirm_by": "2026-12-23T12:00:00Z", "object_within_seconds": 172800, "arbiter": core.digest(pair), "decide_within_seconds": 604800, "if_undecided": "caller",
                  "issued_at": "2026-12-22T10:00:05Z", "expires_at": "2026-12-23T10:00:00Z"}, "provider-desk")
    order_elsewhere = sign(dict(order, record_keeper=author), "provider-desk")
    witness = core.digest(mover)
    order_seen = sign(dict(order, order_id=ident("order with a witness"), slices=[order["slices"][0], dict(order["slices"][1], event_by=witness)]), "provider-desk")
    sell = lambda name, what, **more: other_quote(name, **by_bank, terms=terms(payees=[{"identity": p["payee"], "role": p["role"], "amount": p["amount"]} for p in what["slices"]], **more),
                                          extensions={"order/1": {"order_digest": core.digest(what)}}, critical_extensions=["order/1"])
    for_order, for_order_elsewhere, for_order_seen = sell("order", order), sell("order elsewhere", order_elsewhere), sell("order with a witness", order_seen)
    plans = lambda size: [{"title": "Plans", "content": {"media_type": "text/plain", "size": str(size), "digest": core.raw_digest(b"The plans of the table")}}]
    full, too_full = (sell(f"order with {size} bytes", order, documents=plans(size - len(goods))) for size in (2097152, 2097153))
    agree = {"type": "wwap.acceptance", "version": 1, "operation_key": ident("operation"), "caller": me, "audience": them,
             "quote_digest": core.digest(quote), "max_total": money(2000000), "issued_at": "2026-12-22T10:00:20Z", "expires_at": "2026-12-22T10:05:20Z"}
    accept = lambda signer="caller-agent", **changes: sign(dict(agree, **changes), *([signer] if isinstance(signer, str) else signer))
    acceptance = accept()
    generous = accept(max_total=money(2100000))
    apart = accept(quote_digest=core.digest(kept_apart), max_total=money(2100000))
    apart_second = other_quote("second kept apart", **by_bank)
    accept_second = accept(operation_key=ident("second kept apart operation"), quote_digest=core.digest(apart_second))
    accept_free = accept("caller-free", quote_digest=core.digest(free), max_total=money(0))
    second_key = ident("operation 2")
    acceptance_2 = accept(operation_key=second_key, quote_digest=core.digest(second))
    ordered, ordered_seen = (accept(operation_key=second_key, quote_digest=core.digest(x)) for x in (for_order, for_order_seen))
    later_on = {"issued_at": "2026-12-22T10:02:00Z", "expires_at": "2026-12-22T10:12:00Z"}
    new_quote, new_free = other_quote("new", **later_on), other_quote("new and free", price=money(0), rail="none", terms=terms(payees=[]), **later_on)
    accept_later = lambda what, label, signer="caller-agent", **more: accept(signer, operation_key=ident(label), quote_digest=core.digest(what), issued_at="2026-12-22T10:02:20Z", expires_at="2026-12-22T10:07:20Z", **more)
    text = "Survey section 4 names the north wall. An engineer has to confirm it.".encode()

    def answer_to(taken=acceptance, signer="provider-desk", **changes):
        return sign({"type": "wwap.answer", "version": 1, "operation_key": agree["operation_key"], "issuer": them, "audience": me, "acceptance_digest": core.digest(taken),
                     "content": {"media_type": "text/plain; charset=utf-8", "size": str(len(text)), "digest": core.raw_digest(text)},
                     "sources": [{"digest": core.raw_digest(b"survey section 4"), "title": "Site survey, section 4", "role": "source"}],
                     "limits": ["Based on the survey only"], "issued_at": "2026-12-22T10:01:00Z", **changes}, signer)

    answer = answer_to()
    asks_for = lambda *amounts, taken=apart: answer_to(taken, extensions={"charge/1": [str(x) for x in amounts]}, critical_extensions=["charge/1"])
    lower, zero = asks_for(1700000, 0), asks_for(0, 0)

    def receipt(revision, charged, returned, still, previous=None, signer="provider-desk", issuer=them, status="booked", taken=acceptance, **changes):
        paid = [dict(p, amount=str(charged * int(p["amount"]) // 2000000)) for p in offer["terms"]["payees"]]
        return sign({"type": "wwap.receipt", "version": 1, "receipt_id": ident("receipt"), "revision": str(revision), "previous": previous and core.digest(previous), "issuer": issuer,
                     "caller": me, "provider": them, "operation_key": agree["operation_key"], "acceptance_digest": core.digest(taken), "answer_digest": core.digest(answer) if charged else None,
                     "rail": "prepaid", "charged": money(charged), "returned": money(returned), "still_chargeable": money(still),
                     "payees": paid, "status": status, "recorded_at": "2026-12-22T10:01:01Z", **changes}, signer)

    paid = receipt(1, 2000000, 0, 0)
    returned = receipt(2, 2000000, 500000, 0, paid, status="settled")
    nothing = receipt(1, 0, 0, 0)
    opened = receipt(1, 0, 0, 2000000)
    part_charge = receipt(2, 500000, 0, 0, opened)
    falling = receipt(2, 0, 0, 0, paid)
    same_revision = receipt(2, 2000000, 500000, 0, returned)
    bank_receipt = lambda *given, **more: receipt(*given, signer="keeper-root", issuer=bank, taken=apart, rail="clearing", **more)
    set_apart = bank_receipt(1, 0, 0, 2000000)
    bank_paid = bank_receipt(2, 2000000, 0, 0, set_apart)

    def shared(*parts, algorithm="shake256-512"):
        payees = [dict(offer["terms"]["payees"][i], amount=str(value)) for i, value in parts]
        return bank_receipt(2, sum(n for _, n in parts), 0, 0, set_apart, answer_digest=core.digest(lower, algorithm), payees=payees)

    def operation(state, revision, signer="provider-desk", taken=acceptance, **changes):
        return sign({"type": "wwap.operation", "version": 1, "operation_id": ident("operation id"), "operation_key": agree["operation_key"], "issuer": them,
                     "caller": me, "acceptance_digest": core.digest(taken), "state": state, "revision": str(revision), "recorded_at": "2026-12-22T10:01:02Z",
                     "answer_digest": None, "receipt_digest": None, "code": None, **changes}, signer)

    done = {"answer_digest": core.digest(answer), "receipt_digest": core.digest(paid)}

    def message(kind, at, signer="caller-agent", **changes):
        return sign({"type": kind, "version": 1, "caller": me, "audience": them, "operation_key": agree["operation_key"], "acceptance_digest": core.digest(acceptance),
                     "nonce": ident(kind + at), "issued_at": at, **changes}, *([signer] if isinstance(signer, str) else signer))

    look = lambda at, **changes: message("wwap.lookup", at, **changes)
    shut = lambda at, **changes: message("wwap.close", at, **changes)
    ask_bank = lambda at, signer="caller-agent", **changes: message("wwap.lookup", at, signer, **{"audience": bank, "acceptance_digest": core.digest(apart), **changes})
    ask_table = lambda signer, who, taken: ask_bank("2026-12-22T10:03:00Z", signer, caller=who, operation_key=second_key, acceptance_digest=core.digest(taken))
    stop_agent = sign(stop, "caller-root")
    stop_before, stop_then = (sign(dict(stop, effective_at=f"2026-12-22T{time}Z"), "caller-root") for time in ("10:01:00", "10:02:00"))

    def listing(at, signer="caller-root", **changes):
        return sign({"type": "wwap.open-operations", "version": 1, "caller": me, "audience": them, "since": None, "after": None, "nonce": ident("open" + at), "issued_at": at, **changes}, signer)

    low, high = sorted((acceptance, acceptance_2), key=core.digest)
    between = lambda start, end: next(d for d in (core.raw_digest(b"record %d" % n) for n in range(10 ** 6)) if start < d < end)
    others = [{"type": "wwap.allowance", "digest": between("", core.digest(low)), "open": money(5000000)}, {"type": "wwap.obligation", "digest": between(core.digest(low), core.digest(high)), "open": money(250000)}]

    def row(taken, state="accepted", still=2000000, by=agent, order=None, keeper=them):
        return {"acceptance_digest": core.digest(taken), "operation_key": taken["operation_key"], "caller": taken["caller"], "provider": taken["audience"], "record_keeper": keeper, "order_digest": order and core.digest(order),
                "state": state, "still_chargeable": money(still), "delegation": by and core.digest(by)}

    def reply_list(at="2026-12-22T10:02:00Z", signer="provider-desk", **changes):
        return sign({"type": "wwap.open-operations-list", "version": 1, "issuer": them, "caller": me, "nonce": ident("open" + at), "identity_sequence": "0", "revocations": [], "operations": [row(acceptance)],
                     "other": [], "balances": [money(8000000)], "more": False, "recorded_at": at, **changes}, signer)

    records = {
        "caller": caller, "provider": provider, "source": source, "pair": pair, "keeper": keeper, "agent": agent, "desk": desk, "small": small,
        "caller-1": change(), "caller-1-keeps-agent": keep(agent), "caller-1-keeps-thief": keep(thief),
        "caller-1-unknown-extension": follow(both_sets, **strange), "caller-1-version-2": follow(both_sets, version=2, shape="round"),
        "caller-1-unknown-digest": follow(both_sets, following={"keys_digest": "future-512:" + "0f" * 64, "threshold": 1}), "caller-1-version-2-by-new-keys": follow(["caller-next"], version=2, shape="round"),
        "caller-1-thief-with-an-unknown-extension": follow(["caller-thief", "caller-root"], "caller-thief", **strange),
        "trio": trio, "trio-1": later(trio, trio, 1, ["trio-next"], None, ["trio-1", "future-trio", "trio-next"]), "lookup-trio": look("2026-12-22T10:01:00Z", signer=["trio-1", "trio-2"], caller=core.digest(trio)),
        "painter": delegate(me, "caller-root", "caller-painter", ["ask", "urn:example:paint/1"]), "lookup-by-painter": look("2026-12-22T10:01:00Z", signer="caller-painter"),
        "pair-agent-skipped": delegate(core.digest(pair), ["future-pair"], "pair-agent", ["ask", "spend"], limit), "revocation-of-a-later-sequence": sign(dict(stop, identity_sequence="1"), "caller-next"),
        "acceptance-same-quote-second-digest": accept(operation_key=second_key, quote_digest=core.digest(quote, SECOND)), "close-second-digest": shut("2026-12-22T10:01:30Z", acceptance_digest=core.digest(acceptance, SECOND)),
        "answer-kept-apart-gift": answer_to(apart, **strange), "receipt-by-keeper-gift": bank_receipt(2, 2000000, 0, 0, set_apart, **strange), "receipt-by-keeper-above-the-answer": bank_receipt(2, 2000000, 0, 0, set_apart, answer_digest=core.digest(lower)),
        "operation-accepted-with-an-answer": operation("accepted", 1, answer_digest=core.digest(answer)), "open-list-of-others": reply_list(operations=[dict(row(acceptance), provider=author, record_keeper=bank)]),
        "open-list-two-revocations": reply_list(revocations=sorted([core.digest(stop_before), core.digest(stop_agent)])),
        "asker": delegate(me, "caller-root", "caller-asker", ["ask"]), "no-limits": delegate(me, "caller-root", "caller-free", ["ask", "spend"]),
        "only-the-bank": delegate(me, "caller-root", "caller-bank", ["ask", "spend"], allow(2500000, 20000000, bank)),
        "less-here": delegate(me, "caller-root", "caller-less", ["ask", "spend"], allow(2500000, 20000000) + allow(1999999, 20000000, them)),
        "timed": delegate(me, "caller-root", "caller-timed", ["ask", "spend"], limit, start="2026-12-22T10:00:00Z", end="2026-12-22T11:00:00Z"),
        "self-made": delegate(me, "caller-agent", "caller-self", ["ask", "spend"], limit),
        "pair-asker": delegate(core.digest(pair), ["pair-1", "pair-2"], "pair-asker", ["ask"]),
        "pair-agent-one-signature": delegate(core.digest(pair), ["pair-1"], "pair-agent", ["ask", "spend"], limit),
        "agent-later": delegate(me, "caller-next", "caller-agent", ["ask", "spend"], limit, sequence="1", label="later"),
        "revocation-by-replaced-keys": sign(dict(stop, delegation_ids=[ident("delegation later")]), "caller-root"),
        "rescuer": delegate(me, "caller-root", "caller-rescue", ["recover"], end="2026-12-31T00:00:00Z"), "acceptance-by-rescuer": accept("caller-rescue"),
        "confirms-only": delegate(me, "caller-root", "caller-door", ["ask", "serve", "spend"], allow(2500000, 0)), "acceptance-confirms-only": accept("caller-door"),
        "source-agent": delegate(author, "source-root", "source-agent", ["ask", "spend"], limit), "acceptance-by-agent-of-source": accept("source-agent"),
        "mover": mover, "mover-1": later(mover, mover, 2, ["mover-2", "future-mover"], None, ["mover-1", "mover-2", "future-mover"]), "lookup-mover": look("2026-12-22T10:01:00Z", signer="mover-1", caller=core.digest(mover)),
        "small-again": delegate(me, "caller-root", "caller-small", ["ask", "spend"], allow(2500000, 30000000), label="small again"),
        "quote-cents": cents, "acceptance-cents": accept(quote_digest=core.digest(cents), max_total=dict(money(200), exponent=2)),
        "revocation": stop_agent, "revocation-by-agent": sign(stop, "caller-agent"), "revocation-of-another": sign(dict(stop, delegation_ids=[small["delegation_id"]]), "caller-root"),
        "request": request, "request-other-audience": sign(dict(ask, audience=author), "caller-agent"), "request-unknown-service": sign(dict(ask, service_id="bridge-check"), "caller-agent"),
        "request-other-use": sign(dict(ask, usage=["read", "train"]), "caller-agent"), "request-other-media-type": sign(dict(ask, input=dict(ask["input"], media_type="image/png")), "caller-agent"),
        "request-profile": sign(dict(ask, required_profiles=["wwap:provider/1", "wwap:trade/1"]), "caller-agent"), "request-wish": sign(dict(ask, optional_profiles=["wwap:trade/1"]), "caller-agent"),
        "request-pays-by-bank": pays_by_bank, "request-three-ways-to-pay": three_ways, "request-pays-by-another-bank": sign(dict(ask, payment=[dict(by_bank, record_keeper=author)]), "caller-agent"),
        "request-pays-in-shells": sign(dict(ask, payment=[dict(by_bank, rail="urn:example:shells/1")]), "caller-agent"),
        "quote-by-bank": other_quote("by bank", **by_bank, request_digest=core.digest(pays_by_bank)), "quote-not-by-bank": other_quote("not by bank", request_digest=core.digest(pays_by_bank)),
        "quote-free-by-bank": other_quote("free by bank", price=money(0), rail="none", terms=terms(payees=[]), request_digest=core.digest(pays_by_bank)),
        "quote-mixes-two-ways": other_quote("mixed ways", **by_bank, request_digest=core.digest(three_ways)),
        "quote-outlasts-request": other_quote("outlasts request", expires_at="2026-12-22T11:05:00Z"),
        "quote": quote, "quote-free": free, "quote-2": second, "quote-for-source": for_author, "quote-kept-apart": kept_apart,
        "quote-other-reservation": apart_second, "acceptance-other-reservation": accept_second,
        "acceptance": acceptance, "acceptance-generous": generous, "acceptance-kept-apart": apart, "acceptance-kept-apart-changed": accept(quote_digest=core.digest(kept_apart), max_total=money(2000001)),
        "quote-kept-apart-too": kept_too, "acceptance-kept-apart-too": accept(quote_digest=core.digest(kept_too), max_total=money(2100000), operation_key=second_key),
        "acceptance-kept-apart-2": accept(quote_digest=core.digest(kept_apart), max_total=money(2100000), operation_key=second_key), "answer": answer,
        "quote-kept-apart-gift": with_gift, "acceptance-kept-apart-gift": accept(quote_digest=core.digest(with_gift)), "table": order, "quote-table": for_order, "acceptance-table": ordered,
        "table-2": sign(dict(order, order_id=ident("order 2")), "provider-desk"), "table-elsewhere": order_elsewhere, "quote-table-elsewhere": for_order_elsewhere, "acceptance-table-elsewhere": accept(operation_key=second_key, quote_digest=core.digest(for_order_elsewhere)),
        "answer-kept-apart": answer_to(apart), "answer-kept-apart-lower": lower, "answer-kept-apart-nothing": zero, "answer-kept-apart-above": asks_for(1700001, 0), "answer-kept-apart-short": asks_for(1700000),
        "bank-lookup": ask_bank("2026-12-22T10:02:00Z"), "bank-lookup-by-provider": ask_bank("2026-12-22T10:02:00Z", "provider-root", caller=them), "bank-lookup-at-the-end": ask_bank("2026-12-22T10:15:20Z"),
        **{"bank-lookup-by-provider-" + time: ask_bank("2026-12-22T" + time + "Z", "provider-root", caller=them) for time in ("10:15:19", "10:15:20", "11:25:19", "11:25:20")}, "bank-lookup-by-source": ask_bank("2026-12-22T10:02:00Z", "source-root", caller=author),
        "bank-lookup-of-table-by-source": ask_table("source-root", author, ordered), "bank-lookup-of-table-by-arbiter": ask_table(["pair-1", "pair-2"], core.digest(pair), ordered),
        "table-seen": order_seen, "quote-table-seen": for_order_seen, "acceptance-table-seen": ordered_seen, "bank-lookup-of-table-by-witness": ask_table("mover-1", witness, ordered_seen),
        "quote-table-full": full, "quote-table-too-full": too_full, "acceptance-table-full": accept(operation_key=second_key, quote_digest=core.digest(full)), "acceptance-table-too-full": accept(operation_key=second_key, quote_digest=core.digest(too_full)),
        "bank-lookup-other-digest": ask_bank("2026-12-22T10:02:00Z", acceptance_digest=core.digest(acceptance)), "bank-lookup-after-a-pause": ask_bank("2026-12-22T10:21:00Z", "provider-root", caller=them),
        "acceptance-kept-apart-low": accept(quote_digest=core.digest(kept_apart), max_total=money(1999999)), "acceptance-kept-apart-confirms-only": accept("caller-door", quote_digest=core.digest(kept_apart)),
        "bank-open": listing("2026-12-22T10:02:00Z", audience=bank), "bank-open-since": listing("2026-12-22T10:03:00Z", audience=bank, since="2026-12-22T10:01:00Z"),
        "bank-open-since-later": listing("2026-12-22T10:04:00Z", audience=bank, since="2026-12-22T10:01:01Z"),
        "bank-open-by-provider": listing("2026-12-22T10:02:00Z", "provider-root", audience=bank, caller=them), "bank-open-by-source": listing("2026-12-22T10:02:00Z", "source-root", audience=bank, caller=author),
        "receipt": paid, "receipt-2": returned,
        "receipt-second-names": receipt(1, 2000000, 0, 0, acceptance_digest=core.digest(acceptance, SECOND), answer_digest=core.digest(answer, SECOND)),
        "answer-second-name": answer_to(acceptance_digest=core.digest(acceptance, SECOND)),
        "answer-another-acceptance-second-name": answer_to(acceptance_digest=core.digest(generous, SECOND)),
        "answer-other-key": answer_to(operation_key=second_key),
        "keeper-receipt-other-provider": bank_receipt(2, 2000000, 0, 0, set_apart, provider=author),
        "keeper-receipt-second-name": bank_receipt(2, 2000000, 0, 0, set_apart, acceptance_digest=core.digest(apart, SECOND)),
        "keeper-refusal-other-caller": operation("refused", 1, taken=apart, signer="keeper-root", issuer=bank, caller=author),
        "keeper-refusal-second-name": operation("refused", 1, taken=apart, signer="keeper-root", issuer=bank, acceptance_digest=core.digest(apart, SECOND)),
        "receipt-2-second-name": sign(dict(returned, previous=core.digest(paid, SECOND)), "provider-desk"),
        "receipt-falls-second-name": sign(dict(falling, previous=core.digest(paid, SECOND)), "provider-desk"),
        "receipt-by-keeper-after-a-pause": bank_receipt(2, 0, 0, 2000000, set_apart, extensions={"charge-until/1": "2026-12-22T11:25:20Z"}, recorded_at="2026-12-22T10:21:01Z"),
        "receipt-same-reservation": bank_receipt(1, 0, 0, 2000000, receipt_id=ident("other receipt")),
        "receipt-by-keeper": set_apart, "receipt-by-keeper-lower": shared((0, 1700000), (1, 0)),
        "receipt-accepted-zero": bank_receipt(2, 0, 0, 0, set_apart, answer_digest=core.digest(zero)),
        "receipt-released": bank_receipt(2, 0, 0, 0, set_apart, recorded_at="2026-12-22T10:15:20Z"),
        "receipt-for-another-answer": sign(dict(shared((0, 1700000), (1, 0)), answer_digest=core.digest(answer_to(apart))), "keeper-root"),
        "receipt-split-second-name": shared((0, 700000), (0, 1000000), algorithm=SECOND),
        "receipt-one-unit-moved": shared((0, 1699999), (1, 1)),
        "receipt-one-unit-moved-second-name": shared((0, 1699999), (1, 1), algorithm=SECOND),
        "receipt-reordered": shared((1, 0), (0, 1700000)),
        "receipt-split": shared((0, 700000), (0, 1000000)),
        "receipt-source-over-quote": shared((1, 150000), (0, 1699999), (1, 150001)),
        "acceptance-root": accept("caller-root"), "acceptance-asker": accept("caller-asker"), "acceptance-timed": accept("caller-timed"), "acceptance-self-made": accept("caller-self"),
        "acceptance-thief": accept("caller-thief"), "acceptance-stranger": accept("source-root"), "acceptance-two-keys": accept(["caller-agent", "caller-root"]),
        "acceptance-and-unknown-suite": accept(["caller-agent", "future-caller"]), "acceptance-only-unknown-suite": accept("future-caller"),
        "pair-acceptance": accept(["pair-1", "pair-3"], caller=core.digest(pair)), "pair-acceptance-one-key": accept("pair-1", caller=core.digest(pair)),
        "pair-acceptance-key-and-asker": accept(["pair-1", "pair-asker"], caller=core.digest(pair)), "pair-acceptance-agent": accept("pair-agent", caller=core.digest(pair)),
        "acceptance-changed": accept(max_total=money(2100000), issued_at="2026-12-22T10:00:21Z"), "acceptance-low": accept(max_total=money(1999999)),
        "acceptance-over-delegation": accept(max_total=money(2500001)), "acceptance-exponent": accept(max_total=money(2000000, exponent=2)),
        "acceptance-other-asset": accept(max_total=money(2000000, asset="fiat:USD")), "acceptance-other-audience": accept(audience=author),
        "acceptance-other-quote": accept(quote_digest=core.digest(request)), "acceptance-longer-than-quote": accept(expires_at="2026-12-22T10:10:06Z"),
        "acceptance-other-caller": accept("source-root", caller=author), "acceptance-by-source": accept("source-root", caller=author, quote_digest=core.digest(for_author)),
        "acceptance-same-quote": accept(operation_key=second_key), "acceptance-2": acceptance_2,
        "acceptance-small": accept("caller-small"), "acceptance-small-2": accept("caller-small", operation_key=second_key, quote_digest=core.digest(second)),
        "acceptance-only-the-bank": accept("caller-bank"), "acceptance-less-here": accept("caller-less"), "acceptance-no-limits": accept("caller-free"), "acceptance-free": accept_free,
        "quote-other-issuer": sign(dict(offer, issuer=author), "source-root"), "quote-other-caller": other_quote("q0", caller=author), "quote-other-service": other_quote("q00", service_id="bridge-check"),
        "quote-other-request": other_quote("q1", request_digest=core.digest(agent)), "quote-missing-right": other_quote("q2", terms=terms(rights=["read"])),
        "quote-payees": other_quote("q3", terms=terms(payees=offer["terms"]["payees"][:1])), "quote-dropped-profile": other_quote("q4", selected_profiles=[]),
        "quote-added-profile": other_quote("q5", selected_profiles=["wwap:provider/1", "wwap:verify/1"]), "quote-free-with-price": other_quote("q6", rail="none"),
        "quote-unknown-rail": other_quote("q7", rail="urn:example:shells/1"), "quote-unknown-refund": other_quote("q8", terms=terms(refund="urn:example:maybe/1")),
        "quote-unknown-role": other_quote("q9", terms=terms(payees=[{"identity": them, "role": "urn:example:friend/1", "amount": "2000000"}])),
        "quote-wrong-keeper": other_quote("q10", record_keeper=bank), "quote-other-exponent": other_quote("q11", price=money(2000000, exponent=2)),
        "quote-unknown-asset": other_quote("q12", price=money(2000000, asset="fiat:XXX")),
        "quote-kept-by-the-caller": other_quote("q13", rail="clearing", record_keeper=me), "quote-kept-by-the-provider": other_quote("q14", rail="clearing"),
        "answer-generous-nothing": asks_for(0, 0, taken=generous), "acceptance-by-new-key": accept("caller-next"),
        "lookup-10:01": look("2026-12-22T10:01:00Z"), "lookup-10:02": look("2026-12-22T10:02:00Z"), "lookup-10:10:29": look("2026-12-22T10:10:29Z"), "lookup-10:10:30": look("2026-12-22T10:10:30Z"),
        "lookup-other-digest": look("2026-12-22T10:02:00Z", acceptance_digest=core.digest(quote)), "lookup-by-source": look("2026-12-22T10:02:00Z", signer="source-root", caller=author),
        "open-10:02": listing("2026-12-22T10:02:00Z"), "open-10:03": listing("2026-12-22T10:03:00Z"), "open-after-first": listing("2026-12-22T10:04:00Z", after=core.digest(low)), "open-last-day": listing("2027-01-21T10:00:59Z"), "open-day-after": listing("2027-01-21T10:01:00Z"), "open-too-old": listing("2027-01-21T10:01:00Z"), "open-by-agent": listing("2026-12-22T10:01:00Z", "caller-agent"),
        "open-since-ten": listing("2026-12-22T10:05:00Z", since="2026-12-22T10:00:00Z"), "open-month-since": listing("2027-01-21T10:02:00Z", since="2026-12-22T10:01:00Z"),
        "open-month-since-later": listing("2027-01-21T10:03:00Z", since="2026-12-22T10:01:01Z"), "open-by-new-key": listing("2026-12-22T10:04:00Z", "caller-next"), "open-by-rescuer": listing("2026-12-22T10:01:00Z", "caller-rescue"),
        "revocation-at-10:01": stop_before, "revocation-at-10:02": stop_then,
        "open-list-revoked-at-10:01": reply_list(revocations=[core.digest(stop_before)]), "open-list-revoked-at-10:02": reply_list(revocations=[core.digest(stop_then)]),
        "open-list": reply_list(), "open-list-revoked": reply_list(revocations=[core.digest(stop_agent)]), "open-list-new-keys": reply_list(identity_sequence="1"),
        "open-list-other-nonce": reply_list(nonce=ident("open")), "open-list-by-source": reply_list(signer="source-root", issuer=author), "open-list-to-source": reply_list(caller=author),
        "open-list-cut": reply_list(operations=[row(low)], other=others[:1], more=True), "open-list-cut-after-other": reply_list(operations=[row(low)], other=others, more=True),
        "open-list-rest": reply_list("2026-12-22T10:04:00Z", operations=[row(high)], other=others[1:]),
        "open-list-empty": reply_list(operations=[]),
        "open-list-empty-cut": reply_list(operations=[], more=True),
        "open-list-empty-end": reply_list("2026-12-22T10:04:00Z", operations=[]),
        "open-list-empty-middle": reply_list("2026-12-22T10:04:00Z", operations=[], more=True),
        "open-list-other-alone": reply_list("2026-12-22T10:04:00Z", operations=[], other=others[1:], more=True),
        "bank-list-for-provider": reply_list(signer="keeper-root", issuer=bank, caller=them, operations=[row(apart, keeper=bank)]),
        "bank-list-for-stranger": reply_list(signer="keeper-root", issuer=bank, caller=author, operations=[row(apart, keeper=bank)]),
        "bank-list-for-payee": reply_list(signer="keeper-root", issuer=bank, caller=author, operations=[row(ordered, by=None, order=order, keeper=bank)]),
        "open-list-both-changes": reply_list(identity_sequence="1", revocations=[core.digest(stop_before)]),
        "open-list-revocation-second-name": reply_list(revocations=[core.digest(stop_before, SECOND)]),
        "open-list-old-operation": reply_list("2026-12-22T10:04:00Z", operations=[row(low), row(high)], other=others[1:]), "open-list-old-debt": reply_list("2026-12-22T10:04:00Z", operations=[row(high)], other=others),
        "lookup-10:02:30": look("2026-12-22T10:02:30Z"), "lookup-of-mine-by-source": look("2026-12-22T10:02:30Z", signer="source-root", caller=author), "lookup-with-the-late-copy": look("2027-03-22T10:02:01Z", nonce=ident("late copy")),
        "quote-new": new_quote, "quote-new-free": new_free, "acceptance-new": accept_later(new_quote, "operation 3"), "acceptance-new-free": accept_later(new_free, "operation 4", "caller-free", max_total=money(0)),
        "answer-in-the-last-second": answer_to(issued_at="2026-12-22T10:10:29Z"), "answer-too-late": answer_to(issued_at="2026-12-22T10:10:30Z"),
        "answer-too-late-for-nothing": answer_to(issued_at="2026-12-22T10:10:30Z", extensions={"charge/1": ["0", "0"]}, critical_extensions=["charge/1"]),
        "answer-lower": asks_for(1700000, 0, taken=acceptance), "answer-above": asks_for(1700001, 0, taken=acceptance),
        "lookup-90-days-less": look("2027-03-22T10:01:59Z"), "lookup-90-days": look("2027-03-22T10:02:00Z"), "lookup-90-days-more": look("2027-03-22T10:02:01Z"),
        "close": shut("2026-12-22T10:01:30Z"), "close-other-digest": shut("2026-12-22T10:01:30Z", acceptance_digest=core.digest(quote)),
        "answer-by-source": answer_to(signer="source-root", issuer=author), "answer-to-source": answer_to(audience=author), "answer-to-another-acceptance": answer_to(generous),
        "operation-same-state": operation("ready", 2, operation_id=ident("other operation"), **done),
        "operation-first": operation("accepted", 1, recorded_at="2026-12-22T10:00:30Z"), "operation-accepted": operation("accepted", 1), "operation-ready": operation("ready", 2, **done), "operation-failed": operation("failed", 2, receipt_digest=core.digest(nothing), code="NOT_DELIVERED_IN_TIME"),
        "operation-refused": operation("refused", 1, code="CLOSED_BY_CALLER"), "operation-refused-by-source": operation("refused", 1, signer="source-root", issuer=author),
        "operation-refused-other": operation("refused", 1, taken=generous), "operation-ready-no-answer": operation("ready", 2, receipt_digest=core.digest(paid)),
        "operation-failed-no-receipt": operation("failed", 2), "operation-failed-kept-apart": operation("failed", 2, taken=apart), "operation-ready-no-receipt": operation("ready", 2, answer_digest=core.digest(answer)), "operation-accepted-with-code": operation("accepted", 1, code="NO_CAPACITY"),
        "operation-free-ready": operation("ready", 2, taken=accept_free, answer_digest=core.digest(answer)), "lookup-free": look("2026-12-22T10:02:30Z", acceptance_digest=core.digest(accept_free)),
        "operation-ready-after-the-refund": operation("ready", 3, answer_digest=core.digest(answer), receipt_digest=core.digest(returned)),
        "operation-accepted-kept-apart": operation("accepted", 1, taken=apart), "lookup-kept-apart": look("2026-12-22T10:02:30Z", acceptance_digest=core.digest(apart)),
        "receipt-by-keeper-paid": bank_paid, "receipt-by-keeper-refunded": bank_receipt(3, 2000000, 500000, 0, bank_paid, status="settled"),
        "refused-by-provider": operation("refused", 1, taken=apart), "refused-by-keeper": operation("refused", 1, taken=apart, signer="keeper-root", issuer=bank),
        "receipt-nothing": nothing, "receipt-open": opened, "receipt-half": receipt(1, 1000000, 200000, 1000000), "receipt-generous": receipt(1, 2000000, 0, 0, taken=generous),
        "receipt-too-much": receipt(1, 2000000, 0, 1), "receipt-returned-too-much": receipt(1, 1000000, 1000001, 0), "receipt-stranger": receipt(1, 0, 0, 0, signer="source-root", issuer=author),
        "receipt-payees": receipt(1, 2000000, 0, 0, payees=[dict(offer["terms"]["payees"][0], amount="2000000"), dict(offer["terms"]["payees"][1], amount="1")]),
        "receipt-other-asset": sign(dict(paid, returned=money(0, asset="fiat:USD")), "provider-desk"), "receipt-other-rail": receipt(1, 2000000, 0, 0, rail="clearing"),
        "receipt-1-with-previous": receipt(1, 2000000, 0, 0, paid), "receipt-2-without-previous": receipt(2, 2000000, 500000, 0),
        "receipt-2-small": part_charge,
        "receipt-3-small-return": receipt(3, 500000, 500000, 0, part_charge, status="reversed"),
        "receipt-3-return": receipt(3, 2000000, 2000000, 0, returned, status="reversed"),
        "receipt-2-falls": falling, "receipt-2-rises": receipt(2, 1000000, 0, 0, nothing), "receipt-2-of-another": same_revision,
        "receipt-3-different-id": receipt(3, 2000000, 2000000, 0, returned, status="reversed", receipt_id=ident("another receipt")),
        "receipt-3-after-fall": receipt(3, 2000000, 2000000, 0, falling, status="reversed"),
        "receipt-3-after-same-revision": receipt(3, 2000000, 2000000, 0, same_revision, status="reversed"),
    }
    settle()
    records["acceptance-one-bad-signature"] = spoiled(records["acceptance-two-keys"], 1)
    records["agent-changed"] = dict(agent, expires_at="2027-07-01T00:00:00Z")

    manifest = {"type": "wwap.manifest", "version": 1, "issuer": them, "identity_records": [provider], "delegations": [desk], "revocations": [], "revision": "7",
                "issued_at": "2026-12-22T09:00:00Z", "expires_at": "2027-01-22T09:00:00Z", "profiles": ["wwap:provider/1", "wwap:verify/1"],
                "services": [{"service_id": "survey-check", "kind": "answer", "title": "Survey check", "description": "Reads a site survey and answers one question about it.",
                              "input_types": ["text/plain; charset=utf-8"], "output_types": ["text/plain; charset=utf-8"], "rights": ["read", "remember", "use-internally"], "price_hint": money(2000000)},
                             {"service_id": "account", "kind": "action", "title": "Prepaid balance", "description": "Money comes in by bank transfer and counts on the day when it arrives. The owner takes out the free part "
                              "with a request to this service. It goes back to the bank account from which it came, within 5 days and without a fee. An owner who has lost its keys gets the balance back in the same way "
                              "after 90 days, when it shows the bank statement of the last transfer. There are no other fees.",
                              "input_types": ["text/plain; charset=utf-8"], "output_types": ["text/plain; charset=utf-8"], "rights": []}],
                "endpoints": {"https": ["https://provider.example"]}, "suites": [FAST, "slh-dsa-shake-128s"], "limits": {"max_body_bytes": "4194304", "max_operation_seconds": 3600},
                "assets": [{"asset_id": "fiat:EUR", "exponent": 6}], "payment": [{"rail": "prepaid", "record_keeper": them}, by_bank]}
    ended = sign({"type": "wwap.revocation", "version": 1, "identity": them, "identity_sequence": "0", "delegation_ids": [desk["delegation_id"]],
                  "effective_at": "2026-12-22T09:30:00Z", "reason": "Replaced"}, "provider-root")
    settle()
    show = lambda **changes: sign(dict(manifest, **changes), "provider-desk")
    no_price = {"rail": "none", "record_keeper": them}
    records.update({
        "manifest-free-and-paid": show(payment=[no_price, *manifest["payment"]]),
        "request-free-only": sign(dict(ask, payment=[no_price]), "caller-agent"),
        "request-free-or-bank": sign(dict(ask, payment=[no_price, by_bank]), "caller-agent"),
    })
    records.update({"manifest": show(), "manifest-6": show(revision="6"), "manifest-7-other": show(services=[]), "manifest-8": show(revision="8"), "manifest-now": show(revision=str(core.seconds(manifest["issued_at"]))), "manifest-ahead": show(revision=str(core.seconds(manifest["issued_at"]) + 1)), "manifest-other-issuer": show(issuer=author), "manifest-without-a-price": show(payment=[{"rail": "none", "record_keeper": them}], services=manifest["services"][:1]),
                    "manifest-no-identity-0": sign(dict(manifest, issuer=me, identity_records=[records["caller-1"]], delegations=[]), "caller-next"),
                    "manifest-service-twice": show(services=[manifest["services"][0]] * 2), "manifest-asset-twice": show(assets=[manifest["assets"][0], dict(manifest["assets"][0], exponent=2)]),
                    "manifest-small-limit": show(limits=dict(manifest["limits"], max_body_bytes="1048575")), "manifest-revoked-key": show(revocations=[ended]),
                    "manifest-records-lost": show(revision="8", issued_at="2026-12-22T10:02:00Z", extensions={"records-lost/1": "2026-12-22T10:00:00Z"})})
    settle()
    records["manifest-changed"] = dict(records["manifest"], profiles=["wwap:provider/1"])

    noon = "2026-12-22T10:01:00Z"
    bad, no, unsigned = refused("BINDING_MISMATCH"), refused("NOT_AUTHORIZED"), refused("SIGNATURE_INVALID")
    show = lambda name, rules, expect, record, at=noon, **more: case(name, rules, expect, manifest=record, at=at, **more)
    state = {"identity": them, "sequence": "0"}
    write("manifests", "A manifest and the time. held is the manifest of this issuer that the receiver verified before.", [
        show("manifest", ["WIR-025", "WIR-026"], state, "manifest"), show("one-service-twice", ["WIR-025"], refused("MALFORMED"), "manifest-service-twice"), show("one-asset-twice", ["WIR-025"], refused("MALFORMED"), "manifest-asset-twice"),
        show("newer-revision", ["WIR-025"], state, "manifest-8", held="manifest"), show("same-manifest-again", ["WIR-025"], state, "manifest", held="manifest"),
        show("highest-revision", ["WIR-025"], state, "manifest-now"), show("revision-ahead-of-the-clock", ["WIR-025"], refused("MALFORMED"), "manifest-ahead"),
        show("terms-of-the-balance-are-missing", ["WIR-025"], state, "manifest-7-other"),
        show("older-revision", ["WIR-025"], refused("NOT_CURRENT"), "manifest-6", held="manifest"), show("same-revision-other-content", ["WIR-025"], refused("NOT_CURRENT"), "manifest-7-other", held="manifest"),
        show("last-second", ["WIR-009"], state, "manifest", "2027-01-22T08:59:59Z"), show("at-expiry", ["WIR-009"], refused("NOT_CURRENT"), "manifest", "2027-01-22T09:00:00Z"),
        show("issued-in-the-future", ["WIR-009"], refused("NOT_CURRENT"), "manifest", "2026-12-22T08:54:59Z"), show("issuer-is-not-the-identity", ["WIR-025"], bad, "manifest-other-issuer"),
        show("first-identity-record-missing", ["WIR-025"], bad, "manifest-no-identity-0"), show("message-limit-too-small", ["WIR-025"], refused("MALFORMED"), "manifest-small-limit"),
        show("signed-with-a-revoked-key", ["WIR-023"], no, "manifest-revoked-key"), show("changed-after-signing", ["WIR-011"], unsigned, "manifest-changed"),
        show("records-lost", ["WIR-053"], state, "manifest-records-lost", "2026-12-22T10:02:00Z", held="manifest"),
    ], records)

    need = lambda name, rules, expect, record, at=noon, data=question, manifest="manifest", **more: case(name, rules, expect, manifest=manifest, request=record, input=data.hex(), at=at, **more)
    write("requests", "A provider checks a request and its input bytes against its own manifest. The service has a price unless free is true or the manifest lists only the rail none. The signatures were checked before this step.", [
        need("request", ["WIR-028"], GOOD, "request"), need("optional-profile-not-supported", ["WIR-027"], GOOD, "request-wish"),
        need("required-profile-not-supported", ["WIR-027"], refused("UNSUPPORTED_PROFILE"), "request-profile"), need("other-audience", ["WIR-028"], bad, "request-other-audience"),
        need("unknown-service", ["WIR-028"], bad, "request-unknown-service"), need("use-not-offered", ["WIR-028"], refused("USE_NOT_OFFERED"), "request-other-use"), need("media-type-not-offered", ["WIR-028"], bad, "request-other-media-type"),
        need("input-too-short", ["WIR-028"], bad, "request", data=question[:-1]), need("input-changed", ["WIR-028"], bad, "request", data=question[:-1] + b"!"),
        need("at-expiry", ["WIR-009"], refused("NOT_CURRENT"), "request", "2026-12-22T11:00:00Z"),
        need("a-way-to-pay-in-common", ["WIR-028"], GOOD, "request-pays-by-bank"), need("the-last-of-three-ways-to-pay", ["WIR-028"], GOOD, "request-three-ways-to-pay"),
        need("same-rail-another-record-keeper", ["WIR-028"], refused("NOT_AVAILABLE"), "request-pays-by-another-bank"), need("same-record-keeper-another-rail", ["WIR-028"], refused("NOT_AVAILABLE"), "request-pays-in-shells"),
        need("free-service-and-another-way-to-pay", ["WIR-028"], GOOD, "request-pays-by-another-bank", free=True), need("provider-without-any-price", ["WIR-025", "WIR-028"], GOOD, "request-pays-by-bank", manifest="manifest-without-a-price"),
        need("no-preference-for-a-priced-service", ["WIR-028"], GOOD, "request", manifest="manifest-free-and-paid"),
        need("only-none-for-a-priced-service", ["WIR-028"], refused("NOT_AVAILABLE"), "request-free-only", manifest="manifest-free-and-paid"),
        need("only-none-for-a-free-service", ["WIR-028"], GOOD, "request-free-only", manifest="manifest-free-and-paid", free=True),
        need("a-common-pair-besides-none", ["WIR-028"], GOOD, "request-free-or-bank", manifest="manifest-free-and-paid"),
        need("clock-300-seconds-behind", ["WIR-009"], GOOD, "request", at="2026-12-22T09:55:00Z"),
        need("clock-301-seconds-behind", ["WIR-009"], refused("NOT_CURRENT"), "request", at="2026-12-22T09:54:59Z"),
    ], records)

    def signer(name, rules, expect, record, kind="wwap.acceptance", at=noon, chain=("caller",), by=("agent",), stopped=(), held=None, seen=None, noted=None):
        more = {**({"held": held} if held else {}), **({"seen": list(seen)} if seen else {}), **({"noted": noted} if noted else {})}
        return case(name, rules, expect, record=record, expected_type=kind, at=at,
                    evidence={"identity_records": list(chain), "delegations": list(by), "revocations": list(stopped)}, **more)

    served = {"chain": ("provider",), "by": ("desk",)}
    moved = ("caller", "caller-1")
    after = lambda name, expect, *seen, record="acceptance-root", kind="wwap.acceptance", chain=("caller",): signer(name, ["WIR-019"], expect, record, kind, chain=(), by=(), held={"identity_records": list(chain)}, seen=seen)
    write("signers", "One record, the evidence sent with it and the time. held is what the receiver had verified before. seen lists later identity records that arrived before this record, each in a message of its own, whatever became of it. noted says that the receiver had recorded the digest of this record of the group while this identity_sequence was the newest. "
          "The result says whether the signer may make this statement. The period of the record itself is not checked in this step.", [
        signer("request-by-agent", ["WIR-022"], GOOD, "request", "wwap.request"), signer("quote-by-provider", ["WIR-022"], GOOD, "quote", "wwap.quote", **served),
        signer("answer-by-provider", ["WIR-022"], GOOD, "answer", "wwap.answer", **served), signer("receipt-by-provider", ["WIR-022"], GOOD, "receipt", "wwap.receipt", **served),
        signer("acceptance-by-agent", ["WIR-022"], GOOD, "acceptance"), signer("acceptance-by-identity-key", ["WIR-016"], GOOD, "acceptance-root", by=()),
        signer("evidence-of-two-identities", ["WIR-024"], GOOD, "acceptance", chain=("provider", "caller"), by=("desk", "agent")),
        signer("threshold-of-two", ["WIR-016"], GOOD, "pair-acceptance", chain=("pair",), by=()), signer("one-identity-key-of-two", ["WIR-016"], unsigned, "pair-acceptance-one-key", chain=("pair",), by=()),
        signer("identity-key-and-working-key-do-not-add-up", ["WIR-016"], no, "pair-acceptance-key-and-asker", chain=("pair",), by=("pair-asker",)),
        signer("delegation-below-the-threshold", ["WIR-022"], unsigned, "pair-acceptance-agent", chain=("pair",), by=("pair-agent-one-signature",)),
        signer("two-good-signatures", ["WIR-016"], GOOD, "acceptance-two-keys"), signer("one-good-and-one-bad-signature", ["WIR-016"], unsigned, "acceptance-one-bad-signature"),
        signer("unknown-suite-beside-a-good-signature", ["WIR-016"], GOOD, "acceptance-and-unknown-suite"), signer("only-an-unknown-suite", ["WIR-016"], refused("UNSUPPORTED_SUITE"), "acceptance-only-unknown-suite"),
        signer("agent-without-spend", ["WIR-022"], no, "acceptance-asker", by=("asker",)),
        signer("300-seconds-before-the-delegation", ["WIR-009"], GOOD, "acceptance-timed", by=("timed",), at="2026-12-22T09:55:00Z"), signer("301-seconds-before-the-delegation", ["WIR-009"], refused("NOT_CURRENT"), "acceptance-timed", by=("timed",), at="2026-12-22T09:54:59Z"),
        signer("last-second-of-the-delegation", ["WIR-009"], GOOD, "acceptance-timed", by=("timed",), at="2026-12-22T10:59:59Z"), signer("delegation-ended", ["WIR-009", "WIR-022"], refused("NOT_CURRENT"), "acceptance-timed", by=("timed",), at="2026-12-22T11:00:00Z"),
        signer("delegation-by-working-key", ["WIR-022"], unsigned, "acceptance-self-made", by=("agent", "self-made")), signer("delegation-changed", ["WIR-022"], unsigned, "acceptance", by=("agent-changed",)),
        signer("no-delegation-sent", ["WIR-024"], unsigned, "acceptance", by=()), signer("delegation-held", ["WIR-024"], GOOD, "acceptance", by=(), held={"identity_records": ["caller"], "delegations": ["agent"]}),
        signer("signed-by-stranger", ["WIR-016"], unsigned, "acceptance-stranger"), signer("evidence-of-another-identity", ["WIR-024"], bad, "acceptance", chain=("provider",), by=()),
        signer("identity-held", ["WIR-024"], GOOD, "acceptance", chain=(), held={"identity_records": ["caller"]}),
        signer("before-revocation", ["WIR-023"], GOOD, "acceptance", stopped=("revocation",), at="2026-12-22T11:59:59Z"), signer("at-revocation", ["WIR-009", "WIR-023"], no, "acceptance", stopped=("revocation",), at="2026-12-22T12:00:00Z"),
        signer("revocation-held-but-not-sent", ["WIR-024"], no, "acceptance", at="2026-12-22T12:00:00Z", held={"identity_records": ["caller"], "revocations": ["revocation"]}),
        signer("revocation-of-another-key", ["WIR-023"], GOOD, "acceptance", stopped=("revocation-of-another",), at="2026-12-22T12:00:00Z"),
        signer("later-delegation", ["WIR-023"], GOOD, "acceptance", chain=moved, by=("agent-later",)),
        signer("replaced-keys-cannot-stop-a-later-delegation", ["WIR-023"], GOOD, "acceptance", chain=moved, by=("agent-later",), stopped=("revocation-by-replaced-keys",), at="2026-12-22T12:00:00Z"),
        signer("delegation-of-another-identity", ["WIR-016"], unsigned, "acceptance-by-agent-of-source", chain=("caller", "source"), by=("source-agent",)),
        signer("before-the-change-to-an-unknown-suite", ["WIR-019"], GOOD, "lookup-mover", "wwap.lookup", chain=("mover",), by=()),
        signer("after-the-change-to-an-unknown-suite", ["WIR-019"], refused("UNSUPPORTED_SUITE"), "lookup-mover", "wwap.lookup", chain=("mover",), by=(), held={"identity_records": ["mover", "mover-1"]}),
        after("before-any-change", GOOD), after("after-a-change-with-an-unknown-critical-extension", refused("UNSUPPORTED_CRITICAL"), "caller-1-unknown-extension"), after("after-a-change-in-an-unknown-version", refused("UNSUPPORTED_RECORD"), "caller-1-version-2"),
        after("after-a-change-with-an-unknown-digest", refused("UNSUPPORTED_SUITE"), "caller-1-unknown-digest"), after("unknown-version-without-the-earlier-keys-ends-nothing", GOOD, "caller-1-version-2-by-new-keys"),
        after("keys-without-a-commitment-end-nothing", GOOD, "caller-1-thief-with-an-unknown-extension"), after("new-key-after-a-record-that-can-be-read", GOOD, "caller-1-unknown-extension", "caller-1", record="open-by-new-key", kind="wwap.open-operations"),
        after("before-a-change-that-earlier-keys-of-an-unknown-suite-signed", GOOD, record="lookup-trio", kind="wwap.lookup", chain=("trio",)),
        after("after-a-change-that-earlier-keys-of-an-unknown-suite-signed", refused("UNSUPPORTED_SUITE"), "trio-1", record="lookup-trio", kind="wwap.lookup", chain=("trio",)),
        signer("first-identity-record-twice", ["WIR-024"], refused("MALFORMED"), "acceptance", chain=("caller", "caller")), signer("later-identity-record-twice", ["WIR-024"], refused("MALFORMED"), "acceptance-by-new-key", chain=(*moved, "caller-1"), by=()),
        signer("identity-records-out-of-order", ["WIR-024"], refused("MALFORMED"), "acceptance", chain=("caller-1", "caller")), signer("identity-records-that-do-not-stand-together", ["WIR-024"], refused("MALFORMED"), "acceptance", chain=("caller", "provider", "caller-1")),
        signer("fork-of-the-signer", ["WIR-020", "WIR-024"], refused("IDENTITY_FORKED"), "acceptance", chain=("caller", "caller-1", "caller-1-keeps-agent")),
        signer("fork-of-somebody-else", ["WIR-020", "WIR-024"], GOOD, "quote", "wwap.quote", chain=("caller", "caller-1", "caller-1-keeps-agent", "provider"), by=("desk",)),
        signer("delegation-names-a-later-identity-record", ["WIR-022"], bad, "acceptance", by=("agent-later",)), signer("revocation-names-a-later-identity-record", ["WIR-022", "WIR-023"], bad, "acceptance", stopped=("revocation-of-a-later-sequence",)),
        signer("skipped-signature-that-could-not-reach-the-threshold", ["WIR-016"], unsigned, "pair-acceptance-agent", chain=("pair",), by=("pair-agent-skipped",)),
        signer("purpose-that-the-receiver-does-not-know", ["WIR-022", "WIR-048"], GOOD, "lookup-by-painter", "wwap.lookup", by=("painter",)),
        signer("revocation-by-working-key", ["WIR-022"], unsigned, "acceptance", stopped=("revocation-by-agent",)),
        signer("newer-identity-record", ["WIR-023"], no, "acceptance", chain=moved), signer("newer-identity-record-held-but-not-sent", ["WIR-021", "WIR-024"], no, "acceptance", held={"identity_records": list(moved)}),
        signer("replaced-identity-key", ["WIR-021"], unsigned, "acceptance-root", chain=moved, by=()),
        signer("noted-while-the-replaced-key-was-current", ["WIR-021"], GOOD, "acceptance-root", chain=moved, by=(), noted={"record": "acceptance-root", "identity_sequence": "0"}),
        signer("another-record-was-noted-while-the-key-was-current", ["WIR-021"], unsigned, "acceptance-root", chain=moved, by=(), noted={"record": "acceptance-2", "identity_sequence": "0"}), signer("delegation-kept", ["WIR-023"], GOOD, "acceptance", chain=("caller", "caller-1-keeps-agent")),
        signer("kept-delegation-revoked-by-replaced-keys", ["WIR-023"], no, "acceptance", chain=("caller", "caller-1-keeps-agent"), stopped=("revocation",), at="2026-12-22T12:00:00Z"),
        signer("same-delegation-id-is-not-enough", ["WIR-023"], no, "acceptance", chain=("caller", "caller-1-keeps-thief")),
        signer("question-for-open-operations", ["WIR-055"], GOOD, "open-10:02", "wwap.open-operations", by=()), signer("open-operations-by-a-key-without-recover", ["WIR-022", "WIR-055"], no, "open-by-agent", "wwap.open-operations"),
        signer("open-operations-by-a-recovery-key", ["WIR-022", "WIR-055"], GOOD, "open-by-rescuer", "wwap.open-operations", by=("rescuer",)), signer("recovery-key-cannot-spend", ["WIR-022"], no, "acceptance-by-rescuer", by=("rescuer",)),
        signer("list-of-open-operations", ["WIR-055"], GOOD, "open-list", "wwap.open-operations-list", **served),
        signer("another-record-type", ["WIR-011"], bad, "lookup-10:01"),
        signer("same-acceptance-signed-again-with-new-keys", ["WIR-038"], GOOD, "acceptance-by-new-key", chain=moved, by=()),
    ], records)

    assets = [{"asset_id": "fiat:EUR", "exponent": 6}]
    q = lambda name, rules, expect, record, at=noon, request="request": case(name, rules, expect, request=request, quote=record, assets=assets, at=at)
    write("quotes", "A caller compares a quote with its own request and with the assets of the manifest. The signatures were checked before this step.", [
        q("matching-quote", ["WIR-050"], GOOD, "quote"), q("free-quote", ["WIR-029"], GOOD, "quote-free"), q("independent-record-keeper", ["WIR-029"], GOOD, "quote-kept-apart"),
        q("last-second", ["WIR-009"], GOOD, "quote", "2026-12-22T10:10:04Z"), q("at-expiry", ["WIR-009"], refused("QUOTE_EXPIRED"), "quote", "2026-12-22T10:10:05Z"),
        q("clock-300-seconds-behind", ["WIR-009"], GOOD, "quote", "2026-12-22T09:55:05Z"), q("clock-301-seconds-behind", ["WIR-009"], refused("NOT_CURRENT"), "quote", "2026-12-22T09:55:04Z"),
        q("quote-by-another-issuer", ["WIR-050"], bad, "quote-other-issuer"), q("quote-for-another-caller", ["WIR-050"], bad, "quote-other-caller"), q("quote-for-another-service", ["WIR-050"], bad, "quote-other-service"),
        q("quote-for-another-request", ["WIR-050"], bad, "quote-other-request"), q("requested-right-missing", ["WIR-030"], bad, "quote-missing-right"),
        q("payees-do-not-add-up", ["WIR-030"], bad, "quote-payees"), q("required-profile-dropped", ["WIR-027"], refused("UNSUPPORTED_PROFILE"), "quote-dropped-profile"),
        q("profile-added", ["WIR-027"], refused("UNSUPPORTED_PROFILE"), "quote-added-profile"), q("price-without-payment-method", ["WIR-029"], bad, "quote-free-with-price"),
        q("record-keeper-does-not-fit-the-rail", ["WIR-029"], bad, "quote-wrong-keeper"), q("caller-is-its-own-record-keeper", ["WIR-029"], bad, "quote-kept-by-the-caller"),
        q("provider-is-the-record-keeper-of-a-clearing-rail", ["WIR-029"], bad, "quote-kept-by-the-provider"), q("unknown-rail", ["WIR-048"], refused("UNSUPPORTED_CRITICAL"), "quote-unknown-rail"),
        q("unknown-refund-rule", ["WIR-048"], refused("UNSUPPORTED_CRITICAL"), "quote-unknown-refund"), q("unknown-payee-role", ["WIR-048"], refused("UNSUPPORTED_CRITICAL"), "quote-unknown-role"),
        q("another-exponent", ["WIR-007"], refused("ASSET_MISMATCH"), "quote-other-exponent"), q("asset-not-in-the-manifest", ["WIR-007"], refused("ASSET_MISMATCH"), "quote-unknown-asset"),
        q("a-way-to-pay-that-the-request-names", ["WIR-029"], GOOD, "quote-by-bank", request="request-pays-by-bank"), q("a-way-to-pay-that-the-request-does-not-name", ["WIR-029", "WIR-050"], bad, "quote-not-by-bank", request="request-pays-by-bank"),
        q("free-although-the-request-names-a-way-to-pay", ["WIR-029"], GOOD, "quote-free-by-bank", request="request-pays-by-bank"),
        q("rail-and-record-keeper-from-two-pairs", ["WIR-029", "WIR-050"], bad, "quote-mixes-two-ways", request="request-three-ways-to-pay"),
        q("at-request-expiry", ["WIR-029", "WIR-050"], GOOD, "quote-outlasts-request", "2026-12-22T11:00:00Z"),
        q("at-later-quote-expiry", ["WIR-009", "WIR-050"], refused("QUOTE_EXPIRED"), "quote-outlasts-request", "2026-12-22T11:05:00Z"),
    ], records)

    r = lambda name, rules, expect, record, kind, **more: case(name, rules, expect, quote="quote", acceptance=more.pop("to", "acceptance"), record=record, expected_type="wwap." + kind, **more)
    late = lambda name, proven: r(name, ["WIR-034"], {"accepted": True, "late_charge": proven}, name, "answer", first="operation-first")
    at_bank = lambda *given: dict(r(*given, to="acceptance-kept-apart"), quote="quote-kept-apart")
    counts = lambda name, expect, record, *beside, by=at_bank: dict(by(name, ["WIR-050"], {"accepted": True, "counts": expect}, record, "answer"), beside=list(beside))
    write("replies", "A caller compares one record of the reply with its stored quote and acceptance. content holds the answer bytes, and answer the one that the caller holds beside a receipt. With beside, counts says whether these records of the same purchase make the answer count. With first, the first record of the operation, late_charge says whether the two prove that the provider asks for money after its delivery time. The signatures were checked before this step.", [
        r("answer", ["WIR-050"], GOOD, "answer", "answer", content=text.hex()), r("answer-bytes-changed", ["WIR-050"], bad, "answer", "answer", content=(text[:-1] + b"!").hex()),
        r("answer-bytes-missing", ["WIR-050"], bad, "answer", "answer", content=text[:-1].hex()), r("answer-by-someone-else", ["WIR-050"], bad, "answer-by-source", "answer"),
        r("answer-for-someone-else", ["WIR-050"], bad, "answer-to-source", "answer"), r("answer-to-another-acceptance", ["WIR-050"], bad, "answer-to-another-acceptance", "answer"),
        counts("answer-beside-the-operation-that-names-it", True, "answer", "operation-ready", by=r), counts("answer-beside-an-operation-that-is-not-ready", False, "answer", "operation-accepted", by=r), counts("answer-alone", False, "answer", by=r),
        counts("answer-beside-the-receipt-that-names-it", True, "answer-kept-apart-lower", "receipt-by-keeper-lower"), counts("answer-beside-the-receipt-for-another-answer", False, "answer-kept-apart", "receipt-by-keeper-lower"),
        counts("answer-beside-a-receipt-without-a-charge", False, "answer-kept-apart", "receipt-by-keeper"),
        r("charged-receipt-uses-two-other-names", ["WIR-013", "WIR-036", "WIR-050"], GOOD, "receipt-second-names", "receipt", answer="answer", **BOTH),
        r("answer-and-receipt-name-one-acceptance-differently", ["WIR-013", "WIR-050"], {"accepted": True, "counts": True}, "answer", "answer", beside=["receipt-second-names"], **BOTH),
        late("answer-in-the-last-second", False), late("answer-too-late", True), late("answer-too-late-for-nothing", False),
        r("operation-accepted", ["WIR-034"], GOOD, "operation-accepted", "operation"), r("operation-ready", ["WIR-034"], GOOD, "operation-ready", "operation"), r("operation-failed", ["WIR-034"], GOOD, "operation-failed", "operation"),
        r("failed-without-receipt", ["WIR-034"], bad, "operation-failed-no-receipt", "operation"),
        at_bank("failed-without-receipt-and-the-answer-was-never-sent", ["WIR-034"], GOOD, "operation-failed-kept-apart", "operation"),
        at_bank("answer-with-a-lower-charge", ["WIR-041"], GOOD, "answer-kept-apart-lower", "answer"), at_bank("answer-that-charges-a-payee-too-much", ["WIR-041"], bad, "answer-kept-apart-above", "answer"),
        at_bank("answer-that-leaves-out-a-payee", ["WIR-041"], bad, "answer-kept-apart-short", "answer"), at_bank("receipt-with-a-lower-charge", ["WIR-036", "WIR-041"], GOOD, "receipt-by-keeper-lower", "receipt"),
        dict(at_bank("receipt-with-the-charge-of-the-answer", ["WIR-041"], GOOD, "receipt-by-keeper-lower", "receipt"), answer="answer-kept-apart-lower"),
        dict(at_bank("receipt-with-more-than-the-answer-states", ["WIR-041"], bad, "receipt-by-keeper-above-the-answer", "receipt"), answer="answer-kept-apart-lower"),
        dict(at_bank("right-total-but-one-unit-for-the-wrong-payee", ["WIR-036", "WIR-041"], bad, "receipt-one-unit-moved", "receipt"), answer="answer-kept-apart-lower"),
        dict(at_bank("payees-in-another-order", ["WIR-036", "WIR-041"], GOOD, "receipt-reordered", "receipt"), answer="answer-kept-apart-lower"),
        dict(at_bank("split-payment-with-no-row-for-an-unpaid-source", ["WIR-036", "WIR-041"], GOOD, "receipt-split", "receipt"), answer="answer-kept-apart-lower"),
        at_bank("split-source-above-quote-before-answer", ["WIR-036"], bad, "receipt-source-over-quote", "receipt"),
        at_bank("receipt-with-an-unknown-critical-extension", ["WIR-005", "WIR-027"], refused("UNSUPPORTED_CRITICAL"), "receipt-by-keeper-gift", "receipt"),
        r("accepted-with-an-answer", ["WIR-034"], bad, "operation-accepted-with-an-answer", "operation"),
        at_bank("receipt-with-a-new-delivery-time", ["WIR-036", "WIR-057"], GOOD, "receipt-by-keeper-after-a-pause", "receipt"),
        r("ready-without-answer", ["WIR-034"], bad, "operation-ready-no-answer", "operation"), r("ready-without-receipt", ["WIR-034"], bad, "operation-ready-no-receipt", "operation"), r("accepted-with-error-code", ["WIR-034"], bad, "operation-accepted-with-code", "operation"),
        r("receipt", ["WIR-036"], GOOD, "receipt", "receipt"), r("corrected-receipt", ["WIR-036"], GOOD, "receipt-2", "receipt"), r("part-charged-part-open", ["WIR-036"], GOOD, "receipt-half", "receipt"),
        r("charged-and-open-above-the-price", ["WIR-036"], bad, "receipt-too-much", "receipt"), r("returned-above-charged", ["WIR-036"], bad, "receipt-returned-too-much", "receipt"),
        r("receipt-payees-do-not-add-up", ["WIR-036"], bad, "receipt-payees", "receipt"), r("receipt-with-two-assets", ["WIR-007"], refused("ASSET_MISMATCH"), "receipt-other-asset", "receipt"),
        r("receipt-of-another-rail", ["WIR-036"], bad, "receipt-other-rail", "receipt"), r("receipt-by-someone-else", ["WIR-036"], bad, "receipt-stranger", "receipt"),
        r("first-receipt-with-previous", ["WIR-036"], bad, "receipt-1-with-previous", "receipt"), r("second-receipt-without-previous", ["WIR-036"], bad, "receipt-2-without-previous", "receipt"),
    ], records)

    def has(name, expect, record, question="open-10:02", revocations=(), sequence="0", **options):
        rules = ["WIR-013", "WIR-055"] if "algorithms" in options else ["WIR-055"]
        return case(name, rules, expect, question=question, list=record, revocations=list(revocations), identity_sequence=sequence, **options)
    learned = lambda applied=True, ask_after=None: {"change_applied": applied, "ask_after": ask_after}
    after = {"question": "open-after-first"}
    both_changes = {"sequence": "1", "revocations": ["revocation-at-10:01"]}
    write("lists", "A caller compares a list of open operations with its question. revocations and identity_sequence are the last change of its own keys. change_applied says whether the issuer of the list already applies it. "
          "Before that the caller buys no replacement. ask_after is the last digest when the page was cut, otherwise null. "
          "algorithms lists the supported digest algorithms when there is more than shake256-512. The signatures were checked before this step.", [
        has("list", learned(), "open-list"), has("revocation-not-applied", learned(False), "open-list", revocations=["revocation"]), has("revocation-applied", learned(), "open-list-revoked-at-10:01", revocations=["revocation-at-10:01"]),
        has("revocation-from-the-instant-of-the-list", learned(), "open-list-revoked-at-10:02", revocations=["revocation-at-10:02"]), has("revocation-still-to-come", learned(False), "open-list-revoked", revocations=["revocation"]),
        has("unrelated-revocation-still-to-come", learned(), "open-list-two-revocations", revocations=["revocation-at-10:01"]), has("one-of-two-revocations-still-to-come", learned(False), "open-list-two-revocations", revocations=["revocation-at-10:01", "revocation"]),
        has("operation-of-others", bad, "open-list-of-others"),
        has("new-keys-not-applied", learned(False), "open-list", sequence="1"), has("new-keys-applied", learned(), "open-list-new-keys", sequence="1"),
        has("answer-to-another-question", bad, "open-list-other-nonce"), has("list-by-someone-else", bad, "open-list-by-source"), has("list-for-someone-else", bad, "open-list-to-source"),
        has("list-was-cut", learned(ask_after=core.digest(low)), "open-list-cut"), has("list-was-cut-after-a-debt", learned(ask_after=others[1]["digest"]), "open-list-cut-after-other"),
        has("the-rest-of-the-list", learned(), "open-list-rest", **after), has("operation-that-is-not-after", bad, "open-list-old-operation", **after), has("allowance-that-is-not-after", bad, "open-list-old-debt", **after),
        has("nothing-open", learned(), "open-list-empty"),
        has("no-first-digest", bad, "open-list-empty-cut"),
        has("nothing-after-the-last-digest", learned(), "open-list-empty-end", **after),
        has("no-next-digest", bad, "open-list-empty-middle", **after),
        has("only-a-debt-on-the-next-page", learned(ask_after=others[1]["digest"]), "open-list-other-alone", **after),
        has("asked-by-the-provider", learned(), "bank-list-for-provider", "bank-open-by-provider"),
        has("asked-by-a-stranger", bad, "bank-list-for-stranger", "bank-open-by-source"),
        has("asked-by-a-payee-of-the-order", learned(), "bank-list-for-payee", "bank-open-by-source"),
        has("waiting-for-new-keys", learned(False), "open-list-revoked-at-10:01", **both_changes),
        has("waiting-for-a-revocation", learned(False), "open-list-new-keys", **both_changes),
        has("both-changes-applied", learned(), "open-list-both-changes", **both_changes),
        has("revocation-by-its-other-name", learned(), "open-list-revocation-second-name", revocations=["revocation-at-10:01"], **BOTH),
    ], records)

    step = lambda op, expect, at, **more: {"do": op, **more, "at": at, "expect": expect}
    take = lambda record, expect, at="2026-12-22T10:00:30Z", by="agent": step("accept", expect, at, acceptance=record, delegation=by)
    is_ = lambda state: {"state": state}
    run = lambda name, rules, *steps, **more: {"id": name, "requirements": rules, "quotes": more.get("quotes", ["quote"]), "balance": more.get("balance", "10000000"), **{k: more[k] for k in ("other", "payments", "algorithms") if k in more}, "steps": list(steps)}
    finish = lambda state, expect=None, at=noon, **more: step("finish", expect or is_(state), at, state=state, **more)
    store = lambda time, expect, **more: step("store", expect, "2026-12-22T" + time + "Z", **more)
    last_day = lambda balance: step("open_operations", shown(finished, balance=balance), "2027-01-21T10:00:59Z", record="open-last-day")
    find = lambda record, expect, at=None: step("lookup", expect, at or "2026-12-22T" + (record[7:] if len(record) > 13 else record[7:] + ":00") + "Z", record=record)
    done = take("acceptance", is_("accepted"))
    close = lambda expect, at="2026-12-22T10:01:30Z", record="close": step("close", expect, at, record=record)
    stale, conflict, missing, busy = refused("NOT_CURRENT"), refused("OPERATION_KEY_CONFLICT"), refused("OPERATION_NOT_FOUND"), refused("BUSY")
    both = {"quotes": ["quote", "quote-2"]}
    asked = lambda record, expect, **more: step("open_operations", expect, records[record]["issued_at"], record=record, **more)
    shown = lambda *rows, balance=None, other=(), more=False, revocations=(), sequence="0": {
        "identity_sequence": sequence, "revocations": sorted(core.digest(records[n]) for n in revocations), "operations": sorted(rows, key=lambda x: x["acceptance_digest"]),
        "other": list(other), "balances": [] if balance is None else [money(balance)], "more": more}
    one_row, second_row, finished = row(acceptance), row(acceptance_2), row(acceptance, "ready", 0)
    two_open = shown(one_row, second_row, balance=6000000)
    lose = lambda *keep, count=0, at="2026-12-22T10:01:10Z": step("restore", {"operations": count}, at, keep=list(keep))
    publish = step("announce", {"operations": 0}, "2026-12-22T10:02:00Z", record="manifest-records-lost")
    show_again = lambda at, lookup, expect=is_("ready"), **more: step("give_back", expect, at, record="operation-ready", lookup=lookup, **(more or {"receipt": "receipt"}))
    day = lambda time: "2026-12-22T" + time + "Z"
    back_up, come_back, says_so = step("back_up", {"operations": 1}, day("10:01:02")), step("restore", {"operations": 1}, day("10:01:10")), dict(publish, expect={"operations": 1})
    bring = lambda record, lookup, expect, **more: step("give_back", expect, day("10:02:30"), record=record, lookup=lookup, **more)
    refund = lambda expect, time, **more: step("refund", expect if "error" in expect else {"returns": expect["returns"]}, day(time), amount="500000", **more)
    back, no_more = {"returns": "500000"}, {"returns": "0"}
    shows = lambda name, record, time: step("show_receipt", {"receipt": core.digest(records[name])}, day(time), record=record)
    apart_too, elsewhere = {"of": "acceptance-kept-apart"}, {"quotes": ["quote-kept-apart"]}
    refused_there = lambda expect, time, **more: step("charge_refused", expect if isinstance(expect, dict) else is_(expect), day(time), **apart_too, **more)

    def confirm_charge(name, wrong, right, *, wait=False, **options):
        # Both receipts have the right total. Only one settles the stored answer.
        given = dict(apart_too, answer="answer-kept-apart-lower")
        rules = ["WIR-034", "WIR-036", "WIR-041"]
        steps = [take("acceptance-kept-apart", is_("accepted"))]
        if wait:
            rules.insert(1, "WIR-035")
            steps += [store("10:01:00", bad, answer="answer-to-source", **apart_too),
                      store("10:01:00", is_("accepted"), **given),
                      finish("unknown", at=day("10:01:01"), **apart_too)]
            given = apart_too
        return run(name, ["WIR-013", *rules] if options else rules,
                   *steps,
                   finish("ready", bad, day("10:01:02"), newest=wrong, **given),
                   finish("ready", at=day("10:01:03"), newest=right, **given), **elsewhere, **options)
    booked = [{"digest": core.raw_digest(b"payment 1"), "amount": money(300000), "booked_at": "2026-12-22T10:01:00Z"}]
    write("operations", "Messages in the order in which one provider decides them. The provider is the record keeper, unless the quote names another one, and balance is what the caller has there. "
          "Each step starts from the state that the steps before it left. The signatures were checked before this step, and delegation is null for a signature with an identity key. "
          "state is the one that a signed record of the provider would give at this instant. store and finish are steps of the provider itself, and an error there means that it must not take this step. "
          "operations after a pause, a loss or a rebuild is the number of operations that the provider holds. "
          "On finish, stored lists the exact records that the provider issued. To sign an operation, answer or receipt again, compare its digest with the stored one of that type for this acceptance. Return that digest on a match and BINDING_MISMATCH otherwise. "
          "other has the rows for everything else that the provider holds for the caller, and payments the payments of the caller that it booked. Their digests stand for records that are not shown. "
          "algorithms names the digest algorithms that the provider implements, and is left out when it is shake256-512 alone.", [
        run("accept-then-lookup", ["WIR-033", "WIR-038"], done, finish("ready"), find("lookup-10:01", is_("ready"))),
        run("finish-names-the-acceptance-differently", ["WIR-013", "WIR-034", "WIR-035"], done,
            finish("ready", answer="answer-second-name"), find("lookup-10:01", is_("ready")), last_day(8000000), **BOTH),
        run("finish-names-another-acceptance", ["WIR-013", "WIR-034", "WIR-035"], done,
            finish("ready", bad, answer="answer-another-acceptance-second-name"), find("lookup-10:01", is_("accepted")),
            finish("ready", answer="answer"), last_day(8000000), **BOTH),
        run("finish-checks-the-buyer-and-key", ["WIR-034", "WIR-035"], done,
            finish("ready", bad, answer="answer-to-source"), finish("ready", bad, answer="answer-other-key"),
            find("lookup-10:01", is_("accepted")), finish("ready", answer="answer"), last_day(8000000)),
        run("keeper-refusal-matches-the-purchase", ["WIR-013", "WIR-034", "WIR-041"],
            take("acceptance-kept-apart", is_("accepted")), store("10:10:29", is_("accepted"), **apart_too),
            refused_there(bad, "10:15:21", refusal="keeper-refusal-other-caller"),
            refused_there("failed", "10:15:22", refusal="keeper-refusal-second-name"), **elsewhere, **BOTH),
        run("keeper-receipt-matches-the-purchase", ["WIR-013", "WIR-034", "WIR-036"],
            take("acceptance-kept-apart", is_("accepted")),
            finish("ready", bad, day("10:01:02"), newest="keeper-receipt-other-provider", **apart_too),
            finish("ready", at=day("10:01:03"), newest="keeper-receipt-second-name", **apart_too), **elsewhere, **BOTH),
        confirm_charge("keeper-charge-for-another-answer", "receipt-for-another-answer", "receipt-by-keeper-lower"),
        confirm_charge("keeper-charge-one-unit-moved", "receipt-one-unit-moved", "receipt-split"),
        confirm_charge("keeper-charge-second-name", "receipt-one-unit-moved-second-name", "receipt-split-second-name", **BOTH),
        confirm_charge("stored-before-waiting", "receipt-for-another-answer", "receipt-by-keeper-lower", wait=True),
        confirm_charge("stored-before-waiting-second-name", "receipt-one-unit-moved-second-name", "receipt-split-second-name", wait=True, **BOTH),
        run("accepted-zero-charge", ["WIR-034", "WIR-036", "WIR-041"],
            take("acceptance-kept-apart", is_("accepted")),
            store("10:01:00", is_("accepted"), answer="answer-kept-apart-nothing", **apart_too),
            finish("unknown", at=day("10:01:01"), **apart_too),
            finish("ready", at=day("10:15:21"), newest="receipt-accepted-zero", **apart_too), **elsewhere),
        run("release-before-refusal", ["WIR-013", "WIR-034", "WIR-041", "WIR-054"],
            take("acceptance-kept-apart", is_("accepted")),
            store("10:01:00", is_("accepted"), answer="answer-kept-apart-nothing", **apart_too),
            finish("unknown", at=day("10:01:01"), **apart_too),
            refused_there("unknown", "10:15:21", newest="receipt-released"),
            finish("ready", bad, day("10:15:22"), newest="receipt-released", **apart_too),
            refused_there("failed", "10:15:23", newest="receipt-released", refusal="keeper-refusal-second-name"), **elsewhere, **BOTH),
        run("same-acceptance-twice", ["WIR-033"], done, done), run("repeat-after-expiry", ["WIR-033"], done, take("acceptance", is_("accepted"), "2026-12-22T10:05:20Z")),
        run("repeat-at-the-delivery-deadline", ["WIR-033", "WIR-034"], done,
            take("acceptance", is_("accepted"), day("10:10:29")), take("acceptance", is_("failed"), day("10:10:30")),
            asked("open-last-day", shown(balance=10000000))),
        run("same-key-other-bytes", ["WIR-033"], done, take("acceptance-changed", conflict)),
        run("last-second", ["WIR-009"], take("acceptance", is_("accepted"), "2026-12-22T10:05:19Z")), run("first-delivery-too-late", ["WIR-009", "WIR-033"], take("acceptance", stale, "2026-12-22T10:05:20Z")),
        run("acceptance-longer-than-the-quote", ["WIR-031"], take("acceptance-longer-than-quote", bad)),
        run("correct-after-a-failed-check", ["WIR-033"], take("acceptance-low", refused("LIMIT_TOO_LOW")), find("lookup-10:01", missing), done),
        run("one-quote-two-keys", ["WIR-033"], done, take("acceptance-same-quote", conflict)), run("quote-free-again-after-a-refusal", ["WIR-033"], close(is_("refused")), take("acceptance-same-quote", is_("accepted"), noon)),
        run("one-quote-under-two-digests", ["WIR-013", "WIR-033"], done, take("acceptance-same-quote-second-digest", conflict), **BOTH), run("close-names-the-acceptance-by-its-second-digest", ["WIR-013", "WIR-040"], done, close(is_("accepted"), record="close-second-digest"), **BOTH),
        run("one-key-two-callers", ["WIR-033"], done, take("acceptance-by-source", is_("accepted"), by=None), quotes=["quote", "quote-for-source"]),
        run("acceptance-of-another-callers-quote", ["WIR-031"], take("acceptance-other-caller", bad, by=None)), run("lookup-by-another-caller", ["WIR-038"], done, find("lookup-by-source", missing, "2026-12-22T10:02:00Z")),
        run("lookup-before-delivery", ["WIR-039"], find("lookup-10:01", missing), take("acceptance", is_("accepted"), noon)),
        run("close-before-delivery", ["WIR-040"], close(is_("refused")), take("acceptance", is_("refused"), "2026-12-22T10:01:40Z")), run("close-then-other-bytes", ["WIR-040"], close(is_("refused")), take("acceptance-changed", conflict, "2026-12-22T10:01:40Z")),
        run("close-twice", ["WIR-040"], close(is_("refused")), close(is_("refused"), "2026-12-22T10:03:00Z")), run("close-after-decision", ["WIR-040"], done, close(is_("accepted")), finish("ready", at="2026-12-22T10:01:40Z"), find("lookup-10:02", is_("ready"))),
        run("close-with-other-digest", ["WIR-038"], done, close(conflict, record="close-other-digest")), run("old-close", ["WIR-040"], done, finish("ready"), close(is_("ready"), "2026-12-24T10:00:00Z")),
        # The last quote to this caller ends at 10:10:05. A live acceptance can still reach a slower clock.
        run("close-at-quote-expiry", ["WIR-038", "WIR-040"],
            close(is_("refused"), "2026-12-22T10:10:05Z"), find("lookup-10:10:29", is_("refused"))),
        run("close-after-quote-expiry", ["WIR-033", "WIR-040"],
            close(is_("refused"), "2026-12-22T10:20:04Z"), take("acceptance", is_("refused"), "2026-12-22T10:20:05Z")),
        run("close-at-the-clock-limit", ["WIR-033", "WIR-040"],
            close(is_("refused"), "2026-12-22T10:20:05Z"), take("acceptance", is_("refused"), "2026-12-22T10:20:05Z")),
        run("close-from-the-future", ["WIR-009"], close(stale, "2026-12-22T09:56:29Z")),
        run("lookup-with-other-digest", ["WIR-038"], done, find("lookup-other-digest", conflict, "2026-12-22T10:02:00Z")), run("lookup-sent-twice", ["WIR-038"], done, find("lookup-10:01", is_("accepted")), find("lookup-10:01", stale)),
        run("lookup-300-seconds-old", ["WIR-038"], done, find("lookup-10:01", is_("accepted"), "2026-12-22T10:06:00Z")), run("lookup-301-seconds-old", ["WIR-038"], done, find("lookup-10:01", stale, "2026-12-22T10:06:01Z")),
        run("lookup-301-seconds-early", ["WIR-038"], done, find("lookup-10:10:29", stale, "2026-12-22T10:05:28Z")),
        run("not-delivered-in-time", ["WIR-034"], done, find("lookup-10:10:29", is_("accepted")), find("lookup-10:10:30", is_("failed")), finish("ready", bad, "2026-12-22T10:10:31Z")),
        run("open-charge-is-not-a-failure", ["WIR-034"], done, finish("unknown"), find("lookup-10:10:30", is_("unknown")), finish("failed", at="2026-12-22T10:20:00Z")),
        run("answer-stored-in-time-and-charged-later", ["WIR-034"], done, store("10:10:29", is_("accepted")), find("lookup-10:10:30", is_("accepted")), finish("ready", at="2026-12-22T10:20:00Z"), last_day(8000000)),
        run("answer-stored-at-the-end-of-the-time", ["WIR-034"], done, store("10:10:30", is_("failed")), finish("ready", bad, "2026-12-22T10:10:31Z")),
        run("answer-stored-too-late-under-another-record-keeper", ["WIR-034", "WIR-057"], take("acceptance-kept-apart", is_("accepted")), step("pause", {"operations": 1}, "2026-12-22T10:09:00Z", begins="2026-12-22T10:02:00Z"),
            store("10:10:30", is_("failed"), of="acceptance-kept-apart"), finish("ready", bad, "2026-12-22T10:10:31Z", of="acceptance-kept-apart"), quotes=["quote-kept-apart"]),
        run("effect-known-after-the-end-of-the-time", ["WIR-034"], done, finish("unknown"), store("10:10:30", is_("unknown")), finish("ready", no, "2026-12-22T10:20:00Z"), finish("ready", at="2026-12-22T10:20:00Z", answer="answer-too-late-for-nothing"), last_day(10000000)),
        run("effect-unknown-after-the-end-of-the-time-frees-the-amount", ["WIR-034"], done, finish("unknown"), step("open_operations", shown(row(acceptance, "unknown", 0), balance=10000000), "2027-01-21T10:00:59Z", record="open-last-day")),
        run("effect-unknown-and-the-answer-in-time", ["WIR-034"], done, finish("unknown"), store("10:10:29", is_("unknown")), finish("ready", at="2026-12-22T10:20:00Z"), last_day(8000000)),
        run("unknown-then-ready", ["WIR-034"], done, finish("unknown"), finish("ready")), run("unknown-does-not-go-back", ["WIR-034"], done, finish("unknown"), finish("accepted", bad)),
        run("ready-is-final", ["WIR-034"], done, finish("ready"), finish("failed", bad), finish("unknown", bad)), run("failed-is-final", ["WIR-034"], done, finish("failed"), finish("ready", bad)),
        run("refused-is-final", ["WIR-034"], close(is_("refused")), finish("ready", bad)),
        run("limit-below-price", ["WIR-031"], take("acceptance-low", refused("LIMIT_TOO_LOW"))), run("above-delegated-limit", ["WIR-022"], take("acceptance-over-delegation", no)),
        run("price-without-delegated-limit", ["WIR-022"], take("acceptance-no-limits", no, by="no-limits")), run("free-without-delegated-limit", ["WIR-022"], take("acceptance-free", is_("accepted"), by="no-limits"), quotes=["quote-free"], balance="0"),
        run("limit-for-another-record-keeper", ["WIR-022"], take("acceptance-only-the-bank", no, by="only-the-bank")), run("lower-limit-for-this-record-keeper", ["WIR-022"], take("acceptance-less-here", no, by="less-here")),
        run("key-that-can-confirm-deliveries-and-buy-nothing", ["WIR-022"], take("acceptance-confirms-only", no, by="confirms-only")),
        run("list-open-operations", ["WIR-055"], done, take("acceptance-2", is_("accepted")), asked("open-10:02", two_open), finish("ready", at="2026-12-22T10:02:30Z", of="acceptance"),
            asked("open-10:03", shown(finished, second_row, balance=6000000)), asked("open-10:03", stale), **both),
        run("list-for-an-acceptance-by-identity-keys", ["WIR-055"], take("acceptance", is_("accepted"), by=None), asked("open-10:02", shown(row(acceptance, by=None), balance=8000000))),
        run("list-after-the-content-is-gone", ["WIR-055"], done, finish("ready"), step("open_operations", shown(finished, balance=8000000), "2027-01-21T10:00:59Z", record="open-last-day"),
            asked("open-day-after", shown(balance=8000000)), step("open_operations", stale, "2027-01-21T10:06:01Z", record="open-too-old")),
        run("list-since-the-last-record", ["WIR-055"], done, finish("ready"), asked("open-month-since", shown(finished, balance=8000000)), asked("open-month-since-later", shown(balance=8000000))),
        run("list-of-a-failure-only-with-since", ["WIR-055"], done, finish("failed"), asked("open-10:02", shown(balance=10000000)), asked("open-since-ten", shown(row(acceptance, "failed", 0), balance=10000000))),
        run("closed-operation-is-never-listed", ["WIR-055"], close(is_("refused")), asked("open-since-ten", shown(balance=10000000))),
        run("nothing-left-in-the-balance", ["WIR-055"], done, asked("open-10:02", shown(one_row)), balance="2000000"),
        run("own-answer-asks-for-less", ["WIR-041"], done, finish("ready", answer="answer-lower"), asked("open-10:02", shown(finished, balance=8300000))),
        run("own-answer-asks-too-much-for-one-payee", ["WIR-041"], done, finish("ready", bad, answer="answer-above"), finish("ready")),
        run("list-with-everything-else", ["WIR-055"], done, asked("open-10:02", shown(one_row, balance=8000000, other=others)), other=others),
        run("list-after-a-change-of-keys", ["WIR-055"], done, asked("open-10:02", shown(one_row, balance=8000000, revocations=["revocation"]), evidence=["revocation"]),
            asked("open-by-new-key", shown(one_row, balance=8000000, revocations=["revocation"], sequence="1"), evidence=["caller-1"])),
        run("own-pause-moves-nothing", ["WIR-057"], done, step("pause", {"operations": 1}, "2026-12-22T10:12:00Z", begins="2026-12-22T10:05:00Z"), finish("ready", bad, "2026-12-22T10:12:00Z"), find("lookup-10:10:30", is_("failed"), "2026-12-22T10:12:00Z")),
        run("list-since-shows-a-booked-payment", ["WIR-055"], done, asked("open-10:02", shown(one_row, balance=8000000)), asked("open-since-ten", shown(one_row, balance=8000000, other=[{"type": "wwap.payment", "digest": booked[0]["digest"], "open": money(0)}])), payments=booked),
        run("sign-an-expired-quote-again", ["WIR-029"], step("sign_again", {"digest": core.digest(quote)}, "2026-12-22T10:10:04Z", record="quote"), step("sign_again", refused("QUOTE_EXPIRED"), "2026-12-22T10:10:05Z", record="quote")),
        run("sign-a-quote-again", ["WIR-029"], step("sign_again", {"digest": core.digest(quote)}, noon, record="quote")), run("sign-an-unknown-quote-again", ["WIR-029"], step("sign_again", bad, noon, record="quote-2")),
        run("sign-stored-records-again", ["WIR-038"], done, finish("ready", at=day("10:01:02"), stored=["operation-ready", "answer", "receipt"]),
            step("sign_again", bad, "2027-03-22T10:02:00Z", record="operation-same-state"),
            *(step("sign_again", {"digest": core.digest(records[name])}, "2027-03-22T10:02:00Z", record=name) for name in ("operation-ready", "answer", "receipt")),
            step("sign_again", bad, "2027-03-22T10:02:00Z", record="operation-accepted")),
        run("sign-a-record-of-another-operation-again", ["WIR-038"], done, step("sign_again", bad, noon, record="operation-refused-other")),
        run("undecided-acceptance-with-another-signature", ["WIR-038"], find("lookup-10:01", missing), take("acceptance-root", is_("accepted"), noon, None), take("acceptance", is_("accepted"), noon)),
        run("no-list-while-decisions-are-missing", ["WIR-053"], done, lose(), asked("open-10:02", busy), step("rebuild", {"operations": 1}, "2026-12-22T10:02:30Z"), asked("open-10:03", shown(one_row, balance=8000000))),
        run("lost-record-comes-back", ["WIR-053"], done, finish("ready"), lose(), close(busy), publish, show_again("2026-12-22T10:02:30Z", "lookup-10:02:30"), close(is_("ready"), "2026-12-22T10:02:40Z")),
        run("lost-record-without-the-receipt-that-it-names", ["WIR-053"], done, finish("ready"), lose(), publish, show_again("2026-12-22T10:02:30Z", "lookup-10:02:30", bad, receipt=None), close(busy, "2026-12-22T10:02:40Z")),
        run("lost-record-shown-by-somebody-else", ["WIR-053"], done, finish("ready"), lose(), publish, show_again("2026-12-22T10:02:30Z", "lookup-of-mine-by-source", no), close(busy, "2026-12-22T10:02:40Z")),
        run("new-quotes-while-records-are-incomplete", ["WIR-053"], done, lose(), publish, take("acceptance-new-free", is_("accepted"), "2026-12-22T10:02:30Z", "no-limits"), take("acceptance-new", busy, "2026-12-22T10:02:30Z"),
            step("rebuild", {"operations": 2}, "2026-12-22T10:03:00Z"), take("acceptance-new", is_("accepted"), "2026-12-22T10:03:00Z"), quotes=["quote", "quote-new", "quote-new-free"]),
        run("a-quote-in-the-same-second-as-the-restore", ["WIR-033", "WIR-053"], done, lose(at=day("10:02:00")),
            take("acceptance-new-free", refused("QUOTE_EXPIRED"), day("10:02:23"), "no-limits"),
            take("acceptance-new", refused("QUOTE_EXPIRED"), day("10:02:24")),
            step("rebuild", {"operations": 1}, day("10:02:25")),
            take("acceptance-new", refused("QUOTE_EXPIRED"), day("10:02:26")),
            take("acceptance", is_("accepted"), day("10:02:27")), quotes=["quote", "quote-new", "quote-new-free"]),
        run("lost-record-that-nobody-shows", ["WIR-053"], done, finish("ready"), lose(), publish, find("lookup-90-days-less", busy, "2027-03-22T10:01:59Z"), find("lookup-90-days", missing, "2027-03-22T10:02:00Z")),
        run("lost-record-that-comes-late", ["WIR-053"], done, finish("ready"), lose(), publish, find("lookup-90-days", missing, "2027-03-22T10:02:00Z"), show_again("2027-03-22T10:02:01Z", "lookup-with-the-late-copy"), find("lookup-90-days-more", is_("ready"), "2027-03-22T10:02:01Z")),
        run("backup-without-the-last-purchase", ["WIR-053"], done, take("acceptance-2", is_("accepted")), step("restore", {"operations": 1}, noon, keep=["acceptance-2"]),
            take("acceptance", refused("QUOTE_EXPIRED"), noon), find("lookup-10:01", busy), close(busy), take("acceptance-2", is_("accepted"), noon),
            step("rebuild", {"operations": 2}, "2026-12-22T10:01:45Z"), close(is_("accepted"), "2026-12-22T10:01:50Z"), take("acceptance", is_("accepted"), "2026-12-22T10:01:55Z"), **both),
        run("open-in-the-backup-and-failed-afterwards", ["WIR-053"], done, back_up, finish("failed", at=day("10:01:05"), receipt="receipt-nothing"), come_back, finish("ready", busy, day("10:01:20")), find("lookup-10:01", is_("accepted"), day("10:01:25")),
            store("10:01:30", busy), says_so, bring("operation-failed", "lookup-10:02:30", is_("failed"), receipt="receipt-nothing"), finish("ready", bad, day("10:02:40")),
            step("rebuild", {"operations": 1}, day("10:02:50")), asked("open-10:03", shown(balance=10000000))),
        run("refunded-after-the-backup", ["WIR-053"], done, finish("ready", receipt="receipt"), back_up, refund(back, "10:01:05", receipt="receipt-2"), come_back, shows("receipt", "lookup-10:01", "10:01:20"), refund(busy, "10:01:30", receipt="receipt-2"),
            says_so, bring("operation-ready-after-the-refund", "lookup-10:02:30", is_("ready"), receipt="receipt-2"), shows("receipt-2", "lookup-10:02", "10:02:40"), refund(no_more, "10:02:45"),
            step("rebuild", {"operations": 1}, day("10:02:50")), asked("open-10:03", shown(finished, balance=8500000))),
        run("free-work-open-in-the-backup-and-done-afterwards", ["WIR-053"], take("acceptance-free", is_("accepted"), by="no-limits"), back_up, finish("ready", at=day("10:01:05")), come_back, finish("ready", busy, day("10:01:20")), says_so,
            bring("operation-free-ready", "lookup-free", is_("ready")), finish("ready", bad, day("10:02:40")), quotes=["quote-free"], balance="0"),
        run("open-in-the-backup-and-still-open", ["WIR-053"], done, back_up, come_back, finish("ready", busy, day("10:01:20")), says_so, bring("operation-accepted", "lookup-10:02:30", is_("accepted")), finish("ready", at=day("10:02:40"))),
        run("open-in-the-backup-and-nobody-shows-anything", ["WIR-034", "WIR-053"], done, back_up, come_back, says_so, find("lookup-90-days-less", is_("accepted"), "2027-03-22T10:01:59Z"), find("lookup-90-days", is_("failed"), "2027-03-22T10:02:00Z")),
        run("decided-after-the-restore-goes-on", ["WIR-053"], done, back_up, come_back, says_so, take("acceptance-new-free", is_("accepted"), day("10:02:30"), "no-limits"), finish("ready", at=day("10:02:40"), of="acceptance-new-free"),
            finish("ready", busy, day("10:02:50")), quotes=["quote", "quote-new-free"]),
        run("refund-while-the-record-keeper-is-silent", ["WIR-053"], take("acceptance-kept-apart", is_("accepted")), finish("ready", **apart_too), back_up, refund(back, "10:01:05", **apart_too), come_back, refund(busy, "10:01:20", **apart_too),
            refund(no_more, "10:01:30", newest="receipt-by-keeper-refunded", **apart_too), **elsewhere),
        run("refund-that-the-record-keeper-does-not-know", ["WIR-053"], take("acceptance-kept-apart", is_("accepted")), finish("ready", **apart_too), back_up, come_back, refund(back, "10:01:30", newest="receipt-by-keeper-paid", **apart_too), **elsewhere),
        run("charge-while-the-record-keeper-is-silent", ["WIR-053"], take("acceptance-kept-apart", is_("accepted")), back_up, come_back, says_so, bring("operation-accepted-kept-apart", "lookup-kept-apart", is_("accepted")), finish("ready", busy, day("10:02:40"), **apart_too),
            finish("ready", at=day("10:02:50"), newest="receipt-by-keeper", **apart_too), **elsewhere),
        run("answer-that-reaches-the-record-keeper-too-late", ["WIR-034"], take("acceptance-kept-apart", is_("accepted")), store("10:10:29", is_("accepted"), **apart_too), refused_there("accepted", "10:15:20"), refused_there("failed", "10:15:21", refusal="refused-by-keeper"),
            finish("ready", bad, day("10:15:30"), **apart_too), **elsewhere),
        run("refusal-before-the-moved-end-of-the-time", ["WIR-034", "WIR-057"], take("acceptance-kept-apart", is_("accepted")), store("10:10:29", is_("accepted"), **apart_too), refused_there("accepted", "11:25:19", newest="receipt-by-keeper-after-a-pause"),
            refused_there("accepted", "11:25:20", newest="receipt-by-keeper-after-a-pause"), refused_there("failed", "11:25:21", newest="receipt-by-keeper-after-a-pause", refusal="refused-by-keeper"), **elsewhere),
        run("refusal-that-the-record-keeper-did-not-sign", ["WIR-034"], take("acceptance-kept-apart", is_("accepted")), store("10:10:29", is_("accepted"), **apart_too), refused_there(bad, "10:15:21", refusal="refused-by-provider"),
            finish("ready", at=day("10:15:30"), newest="receipt-by-keeper-paid", **apart_too), **elsewhere),
        run("refusal-beside-a-receipt-with-the-charge", ["WIR-034"], take("acceptance-kept-apart", is_("accepted")), store("10:10:29", is_("accepted"), **apart_too), refused_there("accepted", "10:15:20", newest="receipt-by-keeper-paid"),
            refused_there("accepted", "10:15:21", newest="receipt-by-keeper-paid", refusal="refused-by-keeper"),
            finish("ready", at=day("10:15:30"), **apart_too), **elsewhere),
        run("list-in-two-parts", ["WIR-055"], done, take("acceptance-2", is_("accepted")), asked("open-10:02", shown(row(low), balance=6000000, other=others[:1], more=True), room=2),
            asked("open-after-first", shown(row(high), balance=6000000, other=others[1:]), room=2), other=others, **both),
        run("above-delegated-total", ["WIR-022"], take("acceptance-small", is_("accepted"), by="small"), take("acceptance-small-2", no, by="small"), **both),
        run("delegated-total-free-after-failure", ["WIR-022"], take("acceptance-small", is_("accepted"), by="small"), finish("failed"), take("acceptance-small-2", is_("accepted"), noon, "small"), **both),
        run("one-acceptance-counts-for-both-keys", ["WIR-022"], take("acceptance-small", is_("accepted")), take("acceptance-small", is_("accepted"), noon, "small"), take("acceptance-small-2", no, noon, "small"), take("acceptance-small-2", is_("accepted"), noon), **both),
        run("two-delegations-for-one-key-count-together", ["WIR-022"], take("acceptance-small", is_("accepted"), by="small"), take("acceptance-small-2", no, by="small-again"), **both),
        run("repeat-does-not-replace-the-lower-limit", ["WIR-022", "WIR-033"], take("acceptance-small", is_("accepted"), by="small"),
            take("acceptance-small", is_("accepted"), by="small-again"), take("acceptance-small-2", no, by="small-again"), **both),
        run("limit-in-another-exponent", ["WIR-022"], take("acceptance-cents", no), quotes=["quote-cents"]),
        run("balance-too-low", ["WIR-033"], take("acceptance", refused("FUNDS_NOT_AVAILABLE")), balance="1999999"),
        run("balance-covers-one", ["WIR-033"], done, take("acceptance-2", refused("FUNDS_NOT_AVAILABLE")), finish("failed"), take("acceptance-2", is_("accepted"), noon), balance="3999999", **both),
        run("other-exponent", ["WIR-007"], take("acceptance-exponent", refused("ASSET_MISMATCH"))), run("other-asset", ["WIR-007"], take("acceptance-other-asset", refused("ASSET_MISMATCH"))),
        run("other-audience", ["WIR-031"], take("acceptance-other-audience", bad)), run("other-quote", ["WIR-031"], take("acceptance-other-quote", bad)),
    ], records)

    whole = [p["amount"] for p in offer["terms"]["payees"]]
    view = lambda state, charged=0, still=0, payees=None, **more: {"state": state, "charged": money(charged), "still_chargeable": money(still), "payees": payees or (whole if charged else ["0", "0"]), **more}
    barred = {"state": "refused", "charged": None, "still_chargeable": None, "payees": []}
    apart = lambda name, rules, *steps, **more: {"id": name, "requirements": rules, "record_keeper": more.get("by", bank), "quotes": more.get("quotes", ["quote-kept-apart"]), **{k: more[k] for k in ("balance",) if k in more}, "steps": list(steps)}
    for_ = lambda op, expect, at=noon, to="acceptance-kept-apart", **more: step(op, expect, at, acceptance=to, **more)
    set_aside = view("accepted", 0, 2000000)
    reserve, charge, paid_all = for_("reserve", set_aside), for_("charge", view("accepted", 2000000)), view("accepted", 2000000)
    late, just = "2026-12-22T10:15:20Z", "2026-12-22T10:15:19Z"
    pause = lambda begins, ends, count=1: step("pause", {"operations": count}, day(ends), begins=day(begins))
    charged_at = lambda time: for_("charge", paid_all, day(time))
    too_late = lambda time: for_("charge", no, day(time))
    less = lambda expect, name, at=noon: for_("charge", expect, at, answer="answer-kept-apart-" + name)
    looks = lambda record, expect, at="2026-12-22T10:02:00Z", to="acceptance-kept-apart": for_("lookup", expect, at, to, record=record)
    by_agent = for_("reserve", set_aside, delegation="agent")
    ours, table = row(records["acceptance-kept-apart"], keeper=bank), for_("reserve", set_aside, to="acceptance-table", order="table")
    moved_to = lambda time: view("accepted", 0, 2000000, charge_until=day(time))
    account = {"balance": "5000000"}
    tables = {"quotes": ["quote-kept-apart", "quote-table"]}
    next_day = lambda ends: step("pause", {"operations": 1}, "2026-12-23T" + ends + "Z", begins=day("10:09:00"))
    came_back = for_("pause", moved_to("11:25:20"), day("10:20:00"), begins=day("10:10:00"))
    crash = lambda time: step("crash", {"operations": 1}, day(time))
    twin = lambda name: step("copy", {"copies": 2}, day("10:00:50"), **{"as": name})
    on = lambda name, item: {**item, "copy": name}
    write("record-keepers", "What a record keeper that is not the provider decides. In a close, acceptance only names the operation. The delivery time is counted from the end of the acceptance. "
          "charged, still_chargeable and payees are those of the current receipt. When no amount was ever set aside there is no receipt, so they are null and empty. "
          "On reserve, stored lists the exact receipt that the record keeper issued. To sign a receipt again, compare its digest with the stored one for this acceptance. Return that digest on a match and BINDING_MISMATCH otherwise. "
          "charge_until is the value of charge-until/1 in this receipt after a pause. balance is what the caller of the first quote has there. "
          "operations after a pause is the number of operations that it holds. For the quote of an order these cases show only how the price is set aside, because WWAP Trade decides the rest.", [
        apart("quote-names-another-record-keeper", ["WIR-041"], for_("reserve", bad), by=them), apart("reserve-then-charge", ["WIR-033", "WIR-034"], reserve, charge),
        apart("reserve-twice", ["WIR-041"], reserve, reserve, charge, for_("reserve", paid_all)),
        apart("one-key-other-bytes", ["WIR-033", "WIR-041"], reserve, for_("reserve", conflict, to="acceptance-kept-apart-changed"), for_("charge", conflict, to="acceptance-kept-apart-changed"), charge),
        apart("one-quote-two-keys", ["WIR-033", "WIR-041"], reserve, for_("reserve", conflict, to="acceptance-kept-apart-2"), charge),
        apart("one-quote-two-keys-after-a-close", ["WIR-033", "WIR-041"], for_("close", barred), for_("reserve", set_aside, to="acceptance-kept-apart-2")),
        apart("charge-once", ["WIR-041"], reserve, charge, charge, for_("charge", paid_all, late)), apart("charge-without-reserve", ["WIR-034"], for_("charge", no)),
        apart("last-second-of-the-acceptance", ["WIR-009", "WIR-041"], for_("reserve", set_aside, day("10:05:19"))), apart("acceptance-has-ended", ["WIR-041"], for_("reserve", stale, day("10:05:20"))),
        apart("quote-has-ended-too", ["WIR-041"], for_("reserve", stale, day("10:10:05"))), apart("limit-below-the-price", ["WIR-033", "WIR-041"], for_("reserve", refused("LIMIT_TOO_LOW"), to="acceptance-kept-apart-low"), reserve),
        apart("key-that-can-buy-nothing", ["WIR-022", "WIR-041"], for_("reserve", no, to="acceptance-kept-apart-confirms-only", delegation="confirms-only")),
        apart("balance-too-low", ["WIR-033", "WIR-041"], for_("reserve", refused("FUNDS_NOT_AVAILABLE")), balance="1999999"),
        apart("repeat-after-the-end-of-the-acceptance", ["WIR-033", "WIR-041"], reserve, for_("reserve", set_aside, day("10:05:20"))),
        apart("quote-with-an-unknown-critical-extension", ["WIR-005", "WIR-041"], for_("reserve", refused("UNSUPPORTED_CRITICAL"), to="acceptance-kept-apart-gift"), quotes=["quote-kept-apart-gift"]),
        apart("order", ["WIR-041"], table, **tables), apart("quote-sells-another-order", ["WIR-041"], for_("reserve", bad, to="acceptance-table", order="table-2"), **tables),
        apart("order-names-another-record-keeper", ["WIR-041"], for_("reserve", bad, to="acceptance-table-elsewhere", order="table-elsewhere"), quotes=["quote-table-elsewhere"]),
        apart("documents-and-goods-of-2097152-bytes", ["WIR-030"], for_("reserve", set_aside, to="acceptance-table-full", order="table"), quotes=["quote-table-full"]),
        apart("documents-and-goods-above-2097152-bytes", ["WIR-030"], for_("reserve", refused("MALFORMED"), to="acceptance-table-too-full", order="table"), quotes=["quote-table-too-full"]),
        apart("answer-with-an-unknown-critical-extension", ["WIR-005", "WIR-027"], reserve, less(refused("UNSUPPORTED_CRITICAL"), "gift"), charge),
        apart("answer-asks-for-less", ["WIR-041"], reserve, less(view("accepted", 1700000, payees=["1700000", "0"]), "lower"), less(view("accepted", 1700000, payees=["1700000", "0"]), "lower", late)),
        apart("answer-asks-for-nothing", ["WIR-041"], reserve, less(view("accepted"), "nothing"), less(view("accepted"), "nothing", late)),
        apart("zero-charge-stays-accepted-on-close", ["WIR-041", "WIR-054"], reserve, less(view("accepted"), "nothing"),
              looks("bank-lookup-by-provider-10:15:20", view("accepted"), late), for_("close", view("accepted"), late)),
        apart("answer-asks-too-much-for-one-payee", ["WIR-041"], reserve, less(bad, "above"), charge), apart("answer-leaves-out-a-payee", ["WIR-041"], reserve, less(bad, "short"), charge),
        apart("close-first", ["WIR-033", "WIR-054"], for_("close", barred), for_("reserve", barred), for_("reserve", no, to="acceptance-kept-apart-changed"), for_("charge", no)), apart("close-while-reserved", ["WIR-054"], reserve, for_("close", set_aside), charge),
        apart("close-with-other-digest", ["WIR-038", "WIR-054"], reserve, for_("close", conflict, to="acceptance-kept-apart-changed", provider_agrees=True), charge),
        apart("close-when-the-provider-agrees", ["WIR-054"], reserve, for_("close", view("refused"), provider_agrees=True), for_("charge", no)),
        apart("last-second-of-the-delivery-time", ["WIR-054"], reserve, for_("close", set_aside, just), for_("charge", paid_all, just)),
        apart("close-after-the-delivery-time", ["WIR-054"], reserve, for_("charge", no, late), for_("close", view("refused"), late)), apart("close-after-the-charge", ["WIR-054"], reserve, charge, for_("close", paid_all, late)),
        apart("charge-after-a-pause", ["WIR-057"], reserve, pause("10:10:00", "10:20:00"), charged_at("11:25:19")), apart("charge-too-late-after-a-pause", ["WIR-057"], reserve, pause("10:10:00", "10:20:00"), too_late("11:25:20")),
        apart("receipt-names-the-new-delivery-time", ["WIR-038", "WIR-057"], reserve, pause("10:10:00", "10:20:00"), looks("bank-lookup-after-a-pause", moved_to("11:25:20"), day("10:21:00")), charge),
        apart("close-after-a-pause", ["WIR-054", "WIR-057"], reserve, pause("10:10:00", "10:20:00"), for_("close", moved_to("11:25:20"), day("11:25:19")), for_("close", view("refused"), day("11:25:20"))),
        apart("pause-of-300-seconds", ["WIR-057"], reserve, pause("10:12:00", "10:17:00"), too_late("10:17:00")), apart("pause-of-301-seconds", ["WIR-057"], reserve, pause("10:11:59", "10:17:00"), charged_at("11:20:20")),
        apart("too-late-after-301-seconds", ["WIR-057"], reserve, pause("10:11:59", "10:17:00"), too_late("11:20:21")),
        apart("pause-begins-in-the-last-second", ["WIR-057"], reserve, pause("10:15:19", "10:25:20"), charged_at("11:25:20")), apart("pause-begins-at-the-end", ["WIR-057"], reserve, pause("10:15:20", "10:25:20"), charged_at("11:25:19")),
        apart("too-late-after-a-pause-that-begins-at-the-end", ["WIR-057"], reserve, pause("10:15:20", "10:25:20"), too_late("11:25:20")), apart("pause-begins-one-second-after-the-end", ["WIR-057"], reserve, pause("10:15:21", "10:25:21"), too_late("10:25:21")),
        apart("two-pauses", ["WIR-057"], reserve, pause("10:02:00", "10:08:00"), pause("10:09:00", "10:15:00"), charged_at("11:27:19")), apart("too-late-after-two-pauses", ["WIR-057"], reserve, pause("10:02:00", "10:08:00"), pause("10:09:00", "10:15:00"), too_late("11:27:20")),
        apart("the-hour-comes-again-after-a-day", ["WIR-057"], reserve, pause("10:02:00", "10:08:00"), next_day("10:08:00"), for_("charge", paid_all, "2026-12-23T12:20:19Z")), apart("too-late-although-the-hour-came-again", ["WIR-057"], reserve, pause("10:02:00", "10:08:00"), next_day("10:08:00"), for_("charge", no, "2026-12-23T12:20:20Z")),
        apart("no-second-hour-within-a-day", ["WIR-057"], reserve, pause("10:02:00", "10:08:00"), next_day("10:07:59"), for_("charge", paid_all, "2026-12-23T11:20:18Z")), apart("too-late-without-a-second-hour", ["WIR-057"], reserve, pause("10:02:00", "10:08:00"), next_day("10:07:59"), for_("charge", no, "2026-12-23T11:20:19Z")),
        # TRD-008 gives orders their own hold deadlines. Use two ordinary reservations for WIR-057.
        apart("one-operation-comes-back-before-the-others", ["WIR-053", "WIR-057"], reserve, for_("reserve", set_aside, to="acceptance-other-reservation"),
              came_back, pause("10:10:00", "10:50:00", 2), for_("close", moved_to("11:25:20"), day("11:25:19")), too_late("11:25:20"),
              for_("close", moved_to("11:55:20"), day("11:55:19"), "acceptance-other-reservation"), for_("close", view("refused"), day("11:55:20"), "acceptance-other-reservation"),
              quotes=["quote-kept-apart", "quote-other-reservation"]),
        apart("two-copies-one-note", ["WIR-053"], twin("second"), on("first", reserve), *(on("second", for_("reserve", busy, day(time), "acceptance-table", order="table")) for time in ("10:01:00", "10:01:05")),
              on("first", for_("charge", view("accepted", 2000000), day("10:01:10"))), balance="2000000", **tables),
        apart("backup-with-an-older-note", ["WIR-053"], twin("backup"), reserve, on("backup", step("start", busy, day("10:01:05"))), on("backup", for_("reserve", busy, day("10:01:10"))), for_("charge", paid_all, day("10:01:15"))),
        apart("the-note-is-gone", ["WIR-053"], reserve, step("lose_note", {"operations": 1}, day("10:01:05")), step("start", busy, day("10:01:10")), for_("charge", busy, day("10:01:15"))),
        apart("start-with-the-note-of-the-last-change", ["WIR-053"], reserve, step("start", {"operations": 1}, day("10:01:05")), for_("charge", paid_all, day("10:01:10"))),
        apart("stopped-between-a-change-and-its-note", ["WIR-053"], reserve, crash("10:01:02"), step("start", {"operations": 1}, day("10:01:05")), for_("charge", paid_all, day("10:01:10")), crash("10:01:12"), step("start", {"operations": 1}, day("10:01:15")), looks("bank-lookup", paid_all)),
        apart("stored-records-are-shown-without-the-note", ["WIR-053"], reserve, step("lose_note", {"operations": 1}, day("10:01:05")), step("start", busy, day("10:01:10")), for_("reserve", busy, day("10:01:15")), looks("bank-lookup", set_aside), asked("bank-open", busy),
              for_("close", busy, day("10:02:10"), "acceptance-table"), for_("reserve", busy, day("10:02:15"), "acceptance-table", order="table"), looks("bank-lookup-of-table-by-source", busy, day("10:03:00"), "acceptance-table"),
              for_("close", set_aside, late), looks("bank-lookup-by-provider-10:15:20", set_aside, late), **tables),
        apart("second-copy-takes-its-change-back", ["WIR-053"], reserve, twin("second"), for_("charge", paid_all, day("10:01:10")), on("second", for_("close", busy, day("10:01:15"), provider_agrees=True)), on("second", looks("bank-lookup", set_aside)), looks("bank-lookup", paid_all)),
        apart("another-copy-went-on-before-the-note", ["WIR-053"], reserve, twin("second"), for_("charge", paid_all, day("10:01:10")), crash("10:01:12"), on("second", for_("close", view("refused"), day("10:01:15"), provider_agrees=True)),
              step("start", busy, day("10:01:20")), looks("bank-lookup", set_aside), on("second", looks("bank-lookup", view("refused")))),
        apart("a-zero-charge-and-a-refusal-are-different-changes", ["WIR-041", "WIR-053", "WIR-054"], reserve,
              dict(twin("second"), at=day("10:01:04")), less(view("accepted"), "nothing", day("10:01:10")), crash("10:01:10"),
              on("second", for_("close", view("refused"), day("10:01:10"), provider_agrees=True)),
              step("start", busy, day("10:01:20")), looks("bank-lookup", set_aside), on("second", looks("bank-lookup", view("refused")))),
        apart("two-short-silences-do-not-add-up", ["WIR-057"], reserve, pause("10:02:00", "10:07:00"), pause("10:08:00", "10:13:00"), too_late("10:15:20")),
        apart("pause-does-not-move-the-end-of-an-acceptance", ["WIR-057"], pause("10:00:00", "10:05:20", 0), for_("reserve", stale, day("10:05:20"))),
        apart("lookup-by-the-caller", ["WIR-038"], reserve, looks("bank-lookup", set_aside), looks("bank-lookup", stale)), apart("lookup-by-the-provider", ["WIR-033", "WIR-038"], reserve, looks("bank-lookup-by-provider", set_aside)),
        apart("lookup-by-a-stranger", ["WIR-038"], reserve, looks("bank-lookup-by-source", missing)), apart("lookup-before-anything-was-set-aside", ["WIR-038"], looks("bank-lookup-by-provider", missing)),
        apart("lookup-by-the-provider-frees-what-came-too-late", ["WIR-034", "WIR-054"], reserve, looks("bank-lookup-by-provider-10:15:19", set_aside, just), looks("bank-lookup-at-the-end", set_aside, late), looks("bank-lookup-by-provider-10:15:20", view("refused"), late), for_("charge", no, late)),
        apart("lookup-by-the-provider-after-a-pause", ["WIR-054", "WIR-057"], reserve, pause("10:10:00", "10:20:00"), looks("bank-lookup-by-provider-11:25:19", moved_to("11:25:20"), day("11:25:19")), looks("bank-lookup-by-provider-11:25:20", view("refused"), day("11:25:20"))),
        apart("lookup-by-the-provider-after-the-charge", ["WIR-054"], reserve, charge, looks("bank-lookup-by-provider-10:15:20", paid_all, late)),
        apart("lookup-by-the-provider-after-a-close", ["WIR-038", "WIR-054"], for_("close", barred), looks("bank-lookup-by-provider", barred)),
        apart("lookup-by-a-payee-of-an-order", ["WIR-038"], table, looks("bank-lookup-of-table-by-source", set_aside, day("10:03:00"), "acceptance-table"), **tables),
        apart("lookup-by-the-arbiter-of-an-order", ["WIR-038"], table, looks("bank-lookup-of-table-by-arbiter", set_aside, day("10:03:00"), "acceptance-table"), **tables),
        apart("lookup-by-the-person-who-states-an-event", ["WIR-038"], for_("reserve", set_aside, to="acceptance-table-seen", order="table-seen"), looks("bank-lookup-of-table-by-witness", set_aside, day("10:03:00"), "acceptance-table-seen"), quotes=["quote-table-seen"]),
        apart("sign-a-receipt-again", ["WIR-038"], for_("reserve", set_aside, day("10:01:01"), stored=["receipt-by-keeper"]),
              step("sign_again", bad, "2027-03-22T10:02:00Z", record="receipt-same-reservation"),
              step("sign_again", {"digest": core.digest(records["receipt-by-keeper"])}, "2027-03-22T10:02:00Z", record="receipt-by-keeper"),
              step("sign_again", bad, "2027-03-22T10:02:00Z", record="answer-kept-apart")),
        apart("lookup-with-other-digest", ["WIR-038"], reserve, looks("bank-lookup-other-digest", missing)),
        apart("list-for-the-caller", ["WIR-055"], by_agent, asked("bank-open", shown(ours, balance=3000000)), **account), apart("list-for-the-provider", ["WIR-055"], by_agent, asked("bank-open-by-provider", shown(ours)), **account),
        apart("list-for-a-stranger", ["WIR-055"], by_agent, asked("bank-open-by-source", shown()), **account),
        apart("list-for-a-payee-of-an-order", ["WIR-055"], by_agent, table, asked("bank-open-by-source", shown(row(ordered, by=None, order=order, keeper=bank))), **account, **tables),
        apart("list-after-the-charge-only-with-since", ["WIR-055"], by_agent, charge, asked("bank-open", shown(balance=3000000)), asked("bank-open-since", shown(row(records["acceptance-kept-apart"], still=0, keeper=bank), balance=3000000)),
              asked("bank-open-since-later", shown(balance=3000000)), **account),
        apart("list-after-a-lower-charge", ["WIR-041", "WIR-055"], by_agent, less(view("accepted", 1700000, payees=["1700000", "0"]), "lower"), asked("bank-open", shown(balance=3300000)), **account),
        apart("list-leaves-out-what-was-barred", ["WIR-055"], by_agent, for_("close", view("refused"), provider_agrees=True), asked("bank-open-since", shown(balance=5000000)), **account),
    ], records)

    hold = lambda name, expect, *found, **more: case(name, ["WIR-036", "WIR-041"], expect, quote=more.get("quote", "quote"), acceptance=more.get("to", "acceptance"), evidence=list(found))
    both = lambda *args, **more: dict(hold(*args, **more), requirements=["WIR-013", "WIR-036", "WIR-041"], **BOTH)
    amounts = lambda spent, held, free, *errors: {"spent": str(spent), "held": str(held), "free": str(free), **({"errors": list(errors)} if errors else {})}
    mismatch, separate = "BINDING_MISMATCH", {"quote": "quote-kept-apart", "to": "acceptance-kept-apart"}
    write("set-aside", "The quote and acceptance are given. The signatures have been checked. Receive evidence in the order given, then use all of it (WIR-041). Return spent, held and free as decimal strings in the smallest unit. Only if records were refused, include errors, their codes in input order.", [
        dict(hold("no-evidence", amounts(0, 2000000, 0)), requirements=["WIR-032", "WIR-037", "WIR-041"]), dict(hold("limit-above-the-price", amounts(0, 2100000, 0), to="acceptance-generous"), requirements=["WIR-032", "WIR-037", "WIR-041"]), hold("limit-above-the-price-paid", amounts(2000000, 0, 100000), "receipt-generous", to="acceptance-generous"),
        hold("still-running", amounts(0, 2000000, 0), "operation-accepted"), hold("ready-but-no-receipt", amounts(0, 2000000, 0), "operation-ready"), hold("failed-but-no-receipt", amounts(0, 2000000, 0), "operation-failed"),
        hold("failed-with-receipt", amounts(0, 0, 2000000), "operation-failed", "receipt-nothing"), hold("refused", amounts(0, 0, 2000000), "operation-refused"),
        hold("not-charged-yet", amounts(0, 2000000, 0), "receipt-open"), hold("paid", amounts(2000000, 0, 0), "operation-ready", "receipt"), hold("part-charged-part-open", amounts(800000, 1000000, 200000), "receipt-half"),
        hold("part-returned", amounts(1500000, 0, 500000), "receipt", "receipt-2"), hold("order-does-not-matter", amounts(1500000, 0, 500000), "receipt-2", "receipt"), hold("only-the-correction", amounts(1500000, 0, 500000), "receipt-2"),
        hold("more-than-the-price", amounts(0, 2000000, 0, mismatch), "receipt-too-much"), hold("receipt-from-someone-else", amounts(0, 2000000, 0, mismatch), "receipt-stranger"),
        hold("refusal-from-someone-else", amounts(0, 2000000, 0, mismatch), "operation-refused-by-source"), hold("refusal-of-another-acceptance", amounts(0, 2000000, 0, mismatch), "operation-refused-other"),
        hold("good-and-bad-records", amounts(2000000, 0, 0, mismatch), "receipt-stranger", "receipt"), hold("charge-beside-a-refusal", amounts(2000000, 0, 0), "operation-refused", "receipt"),
        hold("two-first-receipts", amounts(2000000, 0, 0), "receipt-nothing", "receipt"), hold("correction-of-one-of-two-first-receipts", amounts(800000, 1000000, 200000), "receipt", "receipt-half", "receipt-2"),
        hold("correction-that-still-frees-less", amounts(1500000, 0, 500000), "receipt-nothing", "receipt", "receipt-2"), hold("correction-lowers-the-charge", amounts(2000000, 0, 0, mismatch), "receipt", "receipt-2-falls"),
        hold("correction-raises-the-charge", amounts(0, 0, 2000000, mismatch), "receipt-nothing", "receipt-2-rises"), hold("correction-of-another-receipt", amounts(2000000, 0, 0), "receipt", "receipt-2-of-another"), hold("correction-of-a-missing-receipt-frees-less", amounts(1500000, 0, 500000), "receipt-nothing", "receipt-2-of-another"),
        hold("correction-of-a-missing-receipt-came-first", amounts(1500000, 0, 500000), "receipt-2-of-another", "receipt-nothing"),
        hold("equal-free-hold-first", amounts(2000000, 0, 0), "receipt-open", "receipt"),
        hold("equal-free-charge-first", amounts(2000000, 0, 0), "receipt", "receipt-open"),
        hold("charge-cannot-fall-even-if-correction-came-first", amounts(2000000, 0, 0, mismatch), "receipt-2-falls", "receipt"),
        hold("closed-charge-cannot-rise-even-if-correction-came-first", amounts(0, 0, 2000000, mismatch), "receipt-2-rises", "receipt-nothing"),
        hold("previous-names-the-same-revision", amounts(1500000, 0, 500000, mismatch), "receipt", "receipt-2", "receipt-2-of-another"),
        hold("previous-names-the-same-revision-seen-later", amounts(1500000, 0, 500000, mismatch), "receipt-2-of-another", "receipt-2", "receipt"),
        hold("refusal-with-a-hold-and-a-charge", amounts(0, 2000000, 0), "receipt-open", "receipt-half", "operation-refused"),
        hold("refusal-cannot-clear-a-competing-hold", amounts(0, 2000000, 0), "operation-refused", "receipt", "receipt-open", "receipt-2"),
        hold("one-line-with-a-gap", amounts(0, 0, 2000000), "receipt", "receipt-3-return"),
        hold("a-refused-correction-leaves-a-gap", amounts(0, 0, 2000000, mismatch), "receipt", "receipt-2-falls", "receipt-3-return"),
        hold("a-refused-correction-cannot-start-a-line", amounts(2000000, 0, 0, mismatch, mismatch), "receipt-3-small-return", "receipt-2-falls", "receipt"),
        hold("a-gap-cannot-change-the-receipt-id", amounts(2000000, 0, 0, mismatch), "receipt", "receipt-3-different-id"),
        hold("the-named-receipt-shows-the-charge-could-not-rise", amounts(2000000, 0, 0, mismatch, mismatch), "receipt", "receipt-2-falls", "receipt-3-after-fall"),
        hold("another-valid-predecessor-is-on-its-own-line", amounts(1500000, 0, 500000, mismatch), "receipt", "receipt-2", "receipt-2-of-another", "receipt-3-after-same-revision"),
        hold("only-one-line-fits-after-a-gap", amounts(0, 0, 2000000), "receipt-nothing", "receipt", "receipt-3-return"),
        hold("no-line-fits-after-a-gap", amounts(2000000, 0, 0, mismatch), "receipt-half", "receipt", "receipt-3-small-return"),
        hold("a-return-that-could-follow-either-line", amounts(0, 2000000, 0), "receipt-open", "receipt-half", "receipt-3-return"),
        hold("two-returns-after-a-gap", amounts(800000, 1000000, 200000), "receipt-open", "receipt-half", "receipt-3-return", "receipt-3-small-return"),
        hold("two-returns-before-the-older-receipts", amounts(800000, 1000000, 200000), "receipt-3-small-return", "receipt-3-return", "receipt-half", "receipt-open"),
        hold("the-missing-revisions-arrive", amounts(0, 0, 2000000), "receipt", "receipt-open", "receipt-3-return", "receipt-3-small-return", "receipt-2", "receipt-2-small"),
        hold("provider-refuses-but-does-not-keep-the-record", amounts(0, 2100000, 0), "refused-by-provider", **separate), hold("record-keeper-refuses", amounts(0, 0, 2100000), "refused-by-keeper", **separate),
        hold("record-keeper-refuses-after-it-set-the-price-aside", amounts(0, 0, 2100000), "receipt-by-keeper", "refused-by-keeper", **separate), hold("record-keeper-set-the-price-aside", amounts(0, 2000000, 100000), "receipt-by-keeper", **separate),
        hold("record-keeper-states-a-new-delivery-time", amounts(0, 2000000, 100000), "receipt-by-keeper", "receipt-by-keeper-after-a-pause", **separate),
        hold("provider-failed-after-the-record-keeper-refused", amounts(0, 0, 2100000), "refused-by-keeper", "operation-failed-kept-apart", **separate),
        hold("receipt-charges-more-than-the-answer-states", amounts(0, 2000000, 100000, mismatch), "answer-kept-apart-lower", "receipt-by-keeper", "receipt-by-keeper-above-the-answer", **separate),
        hold("lower-charge-in-an-answer-that-came-last", amounts(0, 2000000, 100000, mismatch), "receipt-by-keeper", "receipt-by-keeper-above-the-answer", "answer-kept-apart-lower", **separate),
        hold("one-unit-moved-within-the-quote", amounts(1700000, 0, 400000), "receipt-by-keeper", "receipt-one-unit-moved", **separate),
        hold("one-unit-moved-above-the-answer", amounts(0, 2000000, 100000, mismatch), "receipt-by-keeper", "receipt-one-unit-moved", "answer-kept-apart-lower", **separate),
        both("refund-names-the-previous-receipt-differently", amounts(1500000, 0, 500000), "receipt", "receipt-2-second-name"),
        both("previous-receipt-under-another-name-arrives-last", amounts(1500000, 0, 500000), "receipt-2-second-name", "receipt"),
        both("changed-name-still-cannot-lower-the-charge", amounts(2000000, 0, 0, mismatch), "receipt", "receipt-falls-second-name"),
        both("late-answer-under-another-name-limits-one-payee", amounts(0, 2000000, 100000, mismatch), "receipt-by-keeper", "receipt-one-unit-moved-second-name", "answer-kept-apart-lower", **separate),
        hold("answer-to-another-acceptance-beside-the-receipt", amounts(2000000, 0, 0, mismatch), "answer-generous-nothing", "receipt"),
        hold("record-keeper-charged-less", amounts(1700000, 0, 400000), "receipt-by-keeper", "receipt-by-keeper-lower", **separate), hold("free-service", amounts(0, 0, 0), "operation-free-ready", quote="quote-free", to="acceptance-free"),
    ], records)


def balances():
    """WIR-059: the payment of 2000 can be taken back until the first of March."""
    end, waiting = "2027-03-01T00:00:00Z", lambda x, number=1: {"digest": f"payment-{number}", "open": str(x)}
    view = lambda free, waits=0, owes=0, listed=None, lost=0: {"free": str(free), "waits": str(waits), "owes": str(owes), "lost": str(lost), "listed": [waiting(waits)] if listed is None else listed}
    debt = lambda x, number=1: {"digest": f"return-{number}", "open": str(x)}
    step = lambda do, day, expect, **given: {"do": do, "at": f"2027-{day}T12:00:00Z", **given, "expect": expect}
    comes = lambda expect, waits=False, until=end, day="01-02", number=1, amount=2000: step("paid_in", day, expect, payment={"digest": f"payment-{number}", "amount": str(amount), "reversible_until": until}, waits=waits)
    back = lambda day, expect, amount=2000, number=1, what="payment-1", **more: step("taken_back", day, expect, paper={"digest": f"return-{number}", "name": f"outside:bank/{number}", "for": what, "amount": str(amount), **more})
    spend = lambda day, amount, expect: step("spend", day, expect, amount=str(amount))
    wrong, poor, end_day = refused("BINDING_MISMATCH"), refused("FUNDS_NOT_AVAILABLE"), "03-01"
    run = lambda name, *steps, free="0", rules=("WIR-059",): {"id": name, "requirements": [*rules], "free": free, "steps": list(steps)}
    both = ("WIR-055", "WIR-059")
    before = "2027-02-28T23:59:59Z"
    large = 9007199254740993
    write("balances", "One owner and one asset at a party without a book (WIR-059). free is the starting amount available to spend. at is when the step happens. A new record has issued_at equal to at unless the paper gives an earlier issued_at. A repeated digest keeps its original issued_at. In this exercise collect pays debts in arrival order. "
          'Return one object per step. For a refusal return only {"error": "CODE"}. Otherwise return free (available), waits (held back), owes (debt of the owner), lost (loss of the party) and listed. '
          'Write amounts as decimal strings. listed is an array sorted by digest, empty when nothing is open. Each row has only digest and open, for example {"digest": "payment-2", "open": "0"}. '
          "For each payment that can still be taken back, open is the part that waits, even when zero. For each return on which the owner still owes money, open is the debt. "
          "These abbreviated rows omit the type and asset details of a WIR-055 list.", [
        run("waits-until-it-is-final", comes(view(300, 2000), True), spend("02-01", 301, poor), step("tick", end_day, view(2300, listed=[])), spend("03-02", 2300, view(0, listed=[])), free="300", rules=both),
        run("used-before-it-is-final", comes(view(2000)), spend("01-03", 1500, view(500)), step("tick", end_day, view(500, listed=[])), rules=both),
        run("let-use-later", comes(view(0, 2000), True), step("let_use", "01-05", view(2000), payment="payment-1")),
        run("final-when-it-comes", comes(view(2000, listed=[]), True, "2027-01-01T00:00:00Z")),
        run("rule-names-no-end", comes(view(0, 2000), True, None), step("tick", end_day, view(0, 2000))),
        run("rule-names-no-end-and-the-owner-gets-the-money-back", comes(view(0, 2000), True, None), back("05-01", view(0, listed=[]))),
        run("taken-back-while-it-waits", comes(view(300, 2000), True), back("01-09", view(300, listed=[])), free="300"),
        run("part-taken-back-while-it-waits", comes(view(300, 2000), True), back("01-09", view(300, 1200), 800), step("tick", end_day, view(1500, listed=[])), free="300"),
        run("taken-back-after-it-was-spent", comes(view(2000)), spend("01-03", 1500, view(500)), back("01-09", view(0, owes=1500, listed=[debt(1500)])), spend("01-10", 1, poor), rules=both),
        run("taken-back-from-other-money-of-the-owner", comes(view(2700)), spend("01-03", 500, view(2200)), back("01-09", view(200, listed=[])), free="700"),
        run("taken-back-after-the-end-of-the-rule", comes(view(2000)), back("09-01", view(2000, listed=[], lost=2000))),
        run("taken-back-in-the-second-of-the-end", comes(view(2000)), {**back("03-01", view(2000, listed=[], lost=2000)), "at": end}),
        run("taken-back-one-second-before-the-end", comes(view(2000)), {**back("02-28", view(0, listed=[])), "at": "2027-02-28T23:59:59Z"}),
        run("taken-back-in-two-parts", comes(view(2000)), back("01-09", view(1200), 800), back("01-10", view(0, listed=[]), 1200, 2)),
        run("same-return-twice", comes(view(2000)), back("01-09", view(1200), 800), back("01-10", view(1200), 800)),
        run("same-name-for-another-return", comes(view(2000)), back("01-09", view(1200), 800), back("01-10", refused("OPERATION_KEY_CONFLICT"), 700, digest="return-2"),
            back("01-11", refused("OPERATION_KEY_CONFLICT"), 800, digest="return-3"), back("01-12", view(1200), 800)),
        run("more-than-the-payment", comes(view(5000)), back("01-09", view(3000, listed=[], lost=1), 2001), free="3000"),
        run("sent-back-and-then-taken-back", comes(view(700, 2000), True), back("01-09", view(700, listed=[])), back("01-20", view(700, listed=[], lost=2000), number=2), free="700"),
        run("return-of-an-unknown-payment", comes(view(2000)), back("01-09", wrong, what="payment-2")),
        run("owner-pays-later", comes(view(2000)), spend("01-03", 1500, view(500)), back("01-09", view(0, owes=1500, listed=[debt(1500)])),
            comes(view(1000, owes=1500, listed=[debt(1500)]), until="2027-01-20T00:00:00Z", day="01-20", number=2, amount=1000), step("collect", "01-20", view(0, owes=500, listed=[debt(500)])), rules=both),
        run("money-that-waits-pays-no-debt", comes(view(2000)), spend("01-03", 2000, view(0)), back("01-09", view(0, owes=2000, listed=[debt(2000)])),
            comes(view(0, 1000, 2000, [waiting(1000, 2), debt(2000)]), True, day="01-20", number=2, amount=1000), step("collect", "01-21", view(0, 1000, 2000, [waiting(1000, 2), debt(2000)]))),
        run("signed-before-the-end-but-delivered-after-spending", comes(view(0, 2000), True),
            step("tick", "03-01", view(2000, listed=[])), spend("03-02", 1500, view(500, listed=[])),
            back("03-03", view(0, owes=1300, listed=[debt(1300)]), 1800, issued_at=before),
            back("03-04", view(0, owes=1300, listed=[debt(1300)]), 1800, issued_at=before),
            back("03-05", view(0, owes=1500, listed=[debt(1300), debt(200, 2)], lost=200), 400, 2, issued_at=before), rules=both),
        run("signed-at-the-end-but-delivered-after-spending", comes(view(0, 2000), True),
            spend("03-02", 1500, view(500, listed=[])),
            back("03-03", view(500, listed=[], lost=1800), 1800, issued_at=end)),
        run("name-already-used-and-payment-unknown", comes(view(2000)), back("01-03", view(1300), 700),
            back("01-04", refused("OPERATION_KEY_CONFLICT"), 700, 2, what="payment-9", name="outside:bank/1"),
            back("01-05", wrong, 700, 3, what="payment-9"), step("tick", "01-06", view(1300))),
        run("collect-in-arrival-order-list-in-digest-order", comes(view(2000)), spend("01-03", 2000, view(0)),
            back("01-04", view(0, owes=700, listed=[waiting(0), debt(700, 2)]), 700, 2),
            back("01-05", view(0, owes=2000, listed=[debt(1300), debt(700, 2)]), 1300),
            comes(view(1000, owes=2000, listed=[debt(1300), debt(700, 2)]), until=end, day="03-02", number=2, amount=1000),
            step("collect", "03-03", view(0, owes=1000, listed=[debt(1000)])), rules=both),
        run("one-unit-above-two-to-the-53", comes(view(large), amount=large),
            spend("01-03", large + 1, poor), spend("01-04", large - 1, view(1)),
            back("01-05", view(0, owes=large - 1, listed=[debt(large - 1)]), large)),
    ])


def conversions():
    c = lambda name, amount, exponent, target, expect: case(name, ["WIR-042"], expect, amount=amount, exponent=exponent, target_exponent=target)
    no = refused("ASSET_MISMATCH")
    write("conversions", "An amount that a bridge writes with another exponent. The result is exact or a refusal.", [
        c("more-places", "250", 2, 6, "2500000"), c("fewer-places", "2500000", 6, 2, "250"), c("same-places", "7", 6, 6, "7"), c("nothing", "0", 6, 0, "0"),
        c("a-part-of-a-cent", "2505000", 6, 2, no), c("smallest-part-lost", "2500001", 6, 2, no), c("38-digits", "1" + "0" * 33, 2, 6, "1" + "0" * 37), c("39-digits", "1" + "0" * 34, 2, 6, no),
        c("needs-exact-integers", "9007199254740993", 0, 2, "900719925474099300"),
    ])


def bodies():
    """Shortened records. Only the members that this step reads are shown."""
    none = {"identity_records": [], "delegations": [], "revocations": []}
    thing = {"type": "wwap.example", "version": 1, "signatures": []}
    answer = {"type": "wwap.answer", "version": 1, "operation_key": ident("body"), "signatures": []}
    state = lambda name, about=None: {"type": "wwap.operation", "version": 1, "state": name, "answer_digest": about and core.digest(about), "signatures": []}
    ready, text = state("ready", answer), core.b64(b"The beam carries 4 kN.")
    outcome = lambda **parts: {"operation": None, "answer": None, "content": None, "receipt": None, "with": [], "objects": [], "evidence": none, **parts}
    charged = lambda about, amount: {"type": "wwap.receipt", "version": 1, "answer_digest": core.digest(about), "charged": money(amount), "signatures": []}
    problem = {"type": "about:blank", "title": "Busy", "status": 503, "code": "BUSY"}
    without = lambda body, name: {k: v for k, v in body.items() if k != name}
    file = lambda data: {"media_type": "text/plain", "size": str(len(data)), "digest": core.raw_digest(data)}
    rules, privacy, table, photo = b"Conditions of the workshop", b"What we keep", b"One oak table", b"A photo of the table"
    offer = {"type": "wwap.quote", "version": 1, "terms": {"documents": [{"title": "Conditions", "content": file(rules)}, {"title": "Privacy", "content": file(privacy)}]}, "signatures": []}
    order = {"type": "wwap.order", "version": 1, "goods": file(table), "signatures": []}
    event = {"type": "wwap.event", "version": 1, "evidence": [core.raw_digest(photo)], "signatures": []}
    sale = {**offer, "extensions": {"order/1": {"order_digest": core.digest(order)}}, "critical_extensions": ["order/1"]}
    kind = lambda name: {"type": "wwap." + name, "version": 1, "signatures": []}
    papers, plain = {"record": thing, "with": [], "evidence": none}, {"record": thing, "evidence": none}
    sends = lambda record=thing, extra=(), *files: {"record": record, "with": list(extra), "objects": [core.b64(x) for x in files], "evidence": none}
    ask, good, form, link = {**papers, "input": text}, {"body": "success"}, refused("MALFORMED"), refused("BINDING_MISMATCH")
    says = lambda code: {"body": "error", "code": code}
    q = lambda name, operation, body, expect, rules=("WIR-043",): case(name, list(rules), expect, operation=operation, reply=False, body=body)
    r = lambda name, operation, body, expect, rules=("WIR-043",): case(name, list(rules), expect, operation=operation, reply=True, body=body)
    err = lambda name, change, expect: r(name, "accept", {**problem, **change}, expect, ("WIR-046",))
    write("bodies", "The members of the bodies of section 9.1. The records in them are shortened, because each is checked on its own in other groups. "
          "A success body gives success and an error object gives error. The code is null when a reader of this version does not know it.", [
        q("quote", "quote", ask, good), q("quote-without-input-bytes", "quote", {**ask, "input": ""}, good), q("quote-without-input", "quote", without(ask, "input"), form),
        q("quote-input-with-padding", "quote", {**ask, "input": "AA=="}, form), q("quote-input-with-unused-bits", "quote", {**ask, "input": "AB"}, form),
        q("quote-without-with", "quote", without(ask, "with"), form),
        q("accept", "accept", papers, good), q("accept-without-evidence", "accept", without(papers, "evidence"), form), q("accept-without-with", "accept", plain, form),
        q("accept-with-the-receipt-of-a-record-keeper", "accept", {**papers, "with": [kind("receipt")]}, good, ("WIR-033", "WIR-043")),
        q("accept-with-receipt-and-hold", "accept", {**papers, "with": [kind("receipt"), kind("hold")]}, good, ("WIR-033", "WIR-043")),
        q("accept-with-another-member", "accept", {**papers, "priority": 1}, form), q("accept-record-in-an-array", "accept", {**papers, "record": [thing]}, form), q("with-is-not-an-array", "accept", {**papers, "with": thing}, form),
        q("evidence-without-revocations", "accept", {**papers, "evidence": without(none, "revocations")}, form, ("WIR-024", "WIR-043")),
        q("lookup", "lookup", plain, good), q("lookup-with-with", "lookup", papers, form), q("open-operations", "open-operations", plain, good),
        q("close-alone", "close", papers, good), q("close-with-all-papers", "close", {**papers, "with": [kind("quote"), kind("acceptance"), kind("operation")]}, good, ("WIR-043", "WIR-054")),
        q("close-with-a-paper-as-its-own-member", "close", {**papers, "quote": kind("quote")}, form),
        q("submit", "submit", sends(thing, [thing, thing]), good), q("submit-without-with", "submit", without(sends(), "with"), form), q("submit-without-objects", "submit", papers, form),
        q("submit-with-a-photo", "submit", sends(event, [], photo), good), q("submit-with-a-photo-that-no-record-names", "submit", sends(event, [], photo, table), link),
        q("submit-the-second-document-with-a-further-copy", "submit", sends(offer, [], privacy), good), q("submit-an-acceptance-without-the-documents", "submit", sends(kind("acceptance"), [offer]), good, ("WIR-038", "WIR-043")),
        r("quote-reply", "quote", sends(), good), r("quote-reply-without-with", "quote", without(sends(), "with"), form), r("quote-reply-without-objects", "quote", papers, form),
        r("quote-reply-with-documents", "quote", sends(offer, [], rules, privacy), good, ("WIR-030", "WIR-043")), r("objects-in-another-order", "quote", sends(offer, [], privacy, rules), good),
        r("quote-reply-without-one-document", "quote", sends(offer, [], rules), link, ("WIR-030", "WIR-043")), r("object-that-a-record-in-with-names", "quote", sends(offer, [order], rules, privacy, table), good),
        r("quote-reply-without-the-goods-of-its-order", "quote", sends(sale, [order], rules, privacy), link, ("WIR-030", "WIR-043")),
        r("quote-reply-with-its-order", "quote", sends(sale, [order], rules, privacy, table), good, ("WIR-030", "WIR-043")), r("quote-reply-without-its-order", "quote", sends(sale, [], rules, privacy), link, ("WIR-030", "WIR-043")),
        r("object-that-no-record-names", "quote", sends(offer, [], rules, privacy, table), link), r("changed-document", "quote", sends(offer, [], rules, privacy + b"!"), link),
        r("same-object-twice", "quote", sends(offer, [], rules, privacy, privacy), form), r("object-with-padding", "quote", {**sends(), "objects": [core.b64(b"a") + "=="]}, form),
        r("object-with-unused-bits", "quote", {**sends(), "objects": ["AB"]}, form),
        r("open-operations-reply", "open-operations", papers, good), r("open-operations-reply-with-a-debt", "open-operations", {**papers, "with": [kind("obligation")]}, good, ("WIR-043", "WIR-055")),
        r("open-operations-reply-without-with", "open-operations", plain, form),
        r("submit-reply", "submit", {"records": [thing], "objects": [], "evidence": none}, good), r("submit-reply-with-a-photo", "submit", {"records": [event], "objects": [core.b64(photo)], "evidence": none}, good),
        r("submit-reply-without-objects", "submit", {"records": [thing], "evidence": none}, form),
        r("papers-of-an-operation", "lookup", outcome(operation=state("accepted"), **{"with": [offer, kind("acceptance")], "objects": [core.b64(rules), core.b64(privacy)]}), good, ("WIR-030", "WIR-038", "WIR-043")),
        r("papers-with-an-object-that-no-record-names", "lookup", outcome(operation=state("accepted"), **{"with": [offer, kind("acceptance")], "objects": [core.b64(table)]}), link),
        r("outcome-without-with", "lookup", without(outcome(operation=state("accepted")), "with"), form), r("outcome-without-objects", "accept", without(outcome(operation=state("accepted")), "objects"), form),
        r("answer-in-the-reply-to-a-close", "close", outcome(operation=ready, answer=answer, receipt=thing), form, ("WIR-040", "WIR-043")),
        r("hold-in-the-reply-to-a-close", "close", outcome(receipt=thing, **{"with": [kind("hold")]}), good, ("WIR-043", "WIR-054")),
        r("work-in-progress", "accept", outcome(operation=state("accepted")), good), r("ready-with-content", "lookup", outcome(operation=ready, answer=answer, content=text, receipt=thing), good, ("WIR-038", "WIR-043")),
        r("ready-without-the-content", "lookup", outcome(operation=ready, answer=answer, receipt=thing), good, ("WIR-038", "WIR-043")),
        r("ready-with-the-operation-alone", "accept", outcome(operation=ready, receipt=thing), good, ("WIR-033", "WIR-043")),
        r("empty-content", "lookup", outcome(operation=ready, answer=answer, content="", receipt=thing), good), r("receipt-alone", "close", outcome(receipt=thing), good, ("WIR-043", "WIR-054")),
        r("nothing", "close", outcome(), form), r("member-left-out", "accept", without(outcome(operation=ready, receipt=thing), "content"), form),
        r("answer-too-early", "lookup", outcome(operation=state("accepted"), answer=answer, content=text), link, ("WIR-050",)),
        r("answer-without-operation", "lookup", outcome(answer=answer, content=text, receipt=thing), link, ("WIR-050",)),
        r("answer-beside-the-receipt-that-names-it", "lookup", outcome(answer=answer, receipt=charged(answer, 5)), link, ("WIR-038", "WIR-043")), r("answer-beside-a-receipt-without-a-charge", "lookup", outcome(answer=answer, receipt=charged(answer, 0)), link, ("WIR-043", "WIR-050")),
        r("answer-beside-the-receipt-for-another-answer", "lookup", outcome(answer=answer, receipt=charged({**answer, "operation_key": ident("other body")}, 5)), link, ("WIR-043", "WIR-050")),
        r("answer-too-early-beside-the-receipt-that-names-it", "lookup", outcome(operation=state("unknown"), answer=answer, receipt=charged(answer, 5)), link, ("WIR-043", "WIR-050")),
        r("another-answer", "lookup", outcome(operation=ready, answer={**answer, "operation_key": ident("other body")}, content=text, receipt=thing), link, ("WIR-050",)),
        r("content-without-answer", "lookup", outcome(operation=ready, content=text, receipt=thing), link, ("WIR-043", "WIR-050")),
        err("error", {}, says("BUSY")), err("error-with-every-member", {"code": "NOT_CURRENT", "status": 422, "operation_key": ident("body"), "missing": ["wwap:provider/1"], "retry_after_seconds": 30, "provider_time": "2026-12-22T10:00:00Z"}, says("NOT_CURRENT")),
        err("error-with-an-unknown-member", {"trace": "7f"}, says("BUSY")), err("error-with-an-unknown-code", {"code": "TEAPOT"}, says(None)), err("error-with-a-bad-time", {"provider_time": "today"}, form),
        r("error-without-title", "accept", without(problem, "title"), form, ("WIR-046",)),
        r("refusal-without-papers", "lookup", outcome(operation=state("refused")), good, ("WIR-038", "WIR-040", "WIR-043")),
        r("refusal-with-an-answer", "lookup", outcome(operation=state("refused"), answer=answer, content=text), link, ("WIR-038", "WIR-050")),
    ])


def frames():
    body = {"record": None, "note": "\u20ac"}
    good = core.frame(33, body)
    change = lambda at, value: good[:at] + bytes([value]) + good[at + 1:]
    f = lambda name, data, expect: case(name, ["WIR-045"], expect, bytes=data.hex())
    head = lambda operation, size: b"WWAP\x53" + bytes([operation]) + b"\x00\x00" + size.to_bytes(4, "big")
    loose = b'{"b":1, "a":2}'
    problem = {"type": "about:blank", "title": "Not found", "status": 404, "code": "OPERATION_NOT_FOUND"}
    write("frames", "Read bytes as one whole frame in hexadecimal. Return an object with operation "
          "(the numeric code), response (a boolean) and body (the decoded object), or with error "
          "(the refusal code). A valid frame carrying a problem still has a body.", [
        f("request", good, {"operation": 33, "response": False, "body": body}), f("response", core.frame(33, body, True), {"operation": 33, "response": True, "body": body}),
        f("manifest-request", core.frame(32, {}), {"operation": 32, "response": False, "body": {}}), f("error-response", core.frame(35, problem, True), {"operation": 35, "response": True, "body": problem}),
        f("wrong-magic", change(0, 0x56), refused("MALFORMED")), f("wrong-version", change(4, 0x54), refused("MALFORMED")), f("unknown-operation", change(5, 200), refused("UNSUPPORTED_RECORD")),
        f("unknown-flag", change(7, 2), refused("MALFORMED")), f("length-too-short", change(11, good[11] - 1), refused("MALFORMED")), f("length-too-long", change(11, good[11] + 1), refused("MALFORMED")),
        f("cut-header", good[:11], refused("MALFORMED")), f("not-canonical", head(33, len(loose)) + loose, refused("MALFORMED")), f("body-is-an-array", head(33, 2) + b"[]", refused("MALFORMED")),
        f("above-the-limit-of-an-exchange", head(34, 4194305), refused("TOO_LARGE")),
    ])


GROUPS = {f.__name__: f for f in (encoding, digests, signatures, forms, identities, memories, exchange, balances, conversions, bodies, frames)}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for group in sys.argv[1:] or GROUPS:
        GROUPS[group]()
