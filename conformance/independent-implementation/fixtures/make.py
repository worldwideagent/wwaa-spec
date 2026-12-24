#!/usr/bin/env python3
"""Generate WWAP-SERVICE/0.1 fixture files from hand-written case definitions.

Every expected outcome and open point is written explicitly in this script from
the normative text alone. No implementation is imported and no cryptographic
signatures are computed here.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
VECTORS_PATH = ROOT / "docs" / "proposals" / "service-discovery" / "vectors.json"
KEYS_PATH = HERE / "KEYS.json"

SCHEMA = "WWAA-IMPL-FIXTURES/0.1"
PROFILE = "WWAP-SERVICE/0.1"

with KEYS_PATH.open("r", encoding="utf-8") as fh:
    KEYS = json.load(fh)["keys"]

PUB_SERVICE_A = KEYS["service_a"]["public_key"]
PUB_SETTLE_A = KEYS["settlement_a"]["public_key"]
PUB_SERVICE_B = KEYS["service_b"]["public_key"]
PUB_OTHER_A = KEYS["other_a"]["public_key"]


def jcs_str(s):
    out = ['"']
    for ch in s:
        cp = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif cp == 0x08:
            out.append("\\b")
        elif cp == 0x09:
            out.append("\\t")
        elif cp == 0x0A:
            out.append("\\n")
        elif cp == 0x0C:
            out.append("\\f")
        elif cp == 0x0D:
            out.append("\\r")
        elif cp < 0x20:
            out.append("\\u%04x" % cp)
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def jcs_serialize(val):
    if val is None:
        return "null"
    if val is True:
        return "true"
    if val is False:
        return "false"
    if isinstance(val, int):
        return str(val)
    if isinstance(val, str):
        return jcs_str(val)
    if isinstance(val, list):
        return "[" + ",".join(jcs_serialize(x) for x in val) + "]"
    if isinstance(val, dict):
        items = sorted(val.items(), key=lambda kv: kv[0].encode("utf-16-be"))
        return "{" + ",".join(jcs_str(k) + ":" + jcs_serialize(v) for k, v in items) + "}"
    raise TypeError("Unsupported type for JCS helper: %r" % (type(val),))


def jcs_hex(val):
    return jcs_serialize(val).encode("utf-8").hex()


def signing_input_hex(body):
    raw = (body["profile"] + "\x00").encode("ascii") + jcs_serialize(body).encode("utf-8")
    return raw.hex()


def raw_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def sign_ref(body, key="service_a", patch=None):
    spec = {"body": body if isinstance(body, str) else raw_json(body), "key": key}
    if patch:
        spec["patch"] = patch
    return {"$sign": spec}


def base_rail(**over):
    rail = {
        "rail_id": "clearing",
        "asset_id": "KNC-GENESIS",
        "exponent": 6,
        "proof_policy": "book-v1",
        "finality": "booked",
        "operations": ["reserve", "status", "reconcile", "refund"],
        "allowed_issuers": ["demo:settlement"],
    }
    rail.update(over)
    return rail


def base_offer(**over):
    offer = {
        "profile": PROFILE,
        "issuer": "demo:service",
        "role": "service",
        "capability": "temporal-standing.examine",
        "release": "v1",
        "audience": "demo",
        "sequence": 1,
        "expires": 2000000000,
        "transport": "HTTPS",
        "endpoint": "https://service.example/api",
        "terms": "terms-v1",
        "proof": "proof-v1",
        "effect": "observe",
        "sponsored": False,
        "rails": [base_rail()],
    }
    offer.update(over)
    return offer


def base_settlement(**over):
    offer = {
        "profile": PROFILE,
        "issuer": "demo:settlement",
        "role": "settlement",
        "capability": "settlement.clearing",
        "release": "s1",
        "audience": "demo",
        "sequence": 1,
        "expires": 2000000000,
        "transport": "HTTPS",
        "endpoint": "https://settlement.example/api",
        "terms": "settle-terms-v1",
        "proof": "settle-proof-v1",
        "effect": "settle",
        "sponsored": False,
        "rails": [base_rail(allowed_issuers=[])],
    }
    offer.update(over)
    return offer


def base_withdrawal(**over):
    wd = {
        "profile": PROFILE,
        "issuer": "demo:service",
        "role": "service",
        "capability": "temporal-standing.examine",
        "audience": "demo",
        "sequence": 2,
        "withdrawn": True,
    }
    wd.update(over)
    return wd


def base_trust():
    return [
        {
            "issuer": "demo:service",
            "public_key": PUB_SERVICE_A,
            "roles": ["service", "adapter"],
            "audiences": ["demo"],
        },
        {
            "issuer": "demo:settlement",
            "public_key": PUB_SETTLE_A,
            "roles": ["settlement"],
            "audiences": ["demo"],
        },
        {
            "issuer": "demo:service-b",
            "public_key": PUB_SERVICE_B,
            "roles": ["service", "adapter"],
            "audiences": ["demo"],
        },
        {
            "issuer": "demo:settlement-b",
            "public_key": PUB_OTHER_A,
            "roles": ["settlement"],
            "audiences": ["demo"],
        },
    ]


def case(cid, kind, clause, quote, op, inp, expect=None, open_text=None, allow=None):
    obj = {
        "id": cid,
        "kind": kind,
        "clause": clause,
        "quote": quote,
        "op": op,
        "input": inp,
    }
    if open_text is not None:
        obj["open"] = open_text
        obj["allow"] = allow
    else:
        obj["expect"] = expect
    return obj


# ---------------------------------------------------------------------------
# 1. canonical.json
# ---------------------------------------------------------------------------
def build_canonical():
    c = []
    n = 0

    def add(kind, clause, quote, raw, expect=None, open_text=None, allow=None):
        nonlocal n
        n += 1
        c.append(case(f"CAN-{n:03d}", kind, clause, quote, "canonical", {"raw": raw}, expect, open_text, allow))

    cl_jcs = "wwaa-master-specification-v5.6.2.md folio 108 and ref [160]"
    q_jcs = "Use a conforming RFC 8785 serializer and validation profile. Python json.dumps(sort_keys=True) is not a general JCS implementation; Unicode key ordering and numeric rules differ."
    cl_ij = "wwaa-master-specification-v5.6.2.md ref [160]"
    q_ij = "I-JSON validation, ECMAScript number serialization and UTF-16 property ordering."
    cl_pilot = "PROFILE.md section 2, paragraph after table"
    q_pilot = "The pilot rejects extra fields, duplicate keys, floats, ambiguous identifiers, credentials in URLs, non-HTTPS locators and unknown critical versions."

    add("positive", cl_jcs, q_jcs, ' { "b" : 1 , "a" : 2 } ',
        {"status": "ok", "value": {"bytes": jcs_hex({"a": 2, "b": 1})}})

    add("positive", cl_jcs, q_jcs, '{"z":[3,1,2],"a":{"d":true,"c":false,"b":null}}',
        {"status": "ok", "value": {"bytes": jcs_hex({"a": {"b": None, "c": False, "d": True}, "z": [3, 1, 2]})}})

    # RFC 8785 UTF-16 code unit ordering: U+10000 (0xD800 0xDC00) sorts BEFORE U+E000 (0xE000).
    add("positive", cl_ij, q_ij, '{"\\ue000":1,"\\ud800\\udc00":2}',
        {"status": "ok", "value": {"bytes": jcs_hex({"\U00010000": 2, "\ue000": 1})}})

    # RFC 8785 UTF-16 code unit ordering: U+1F600 (0xD83D 0xDE00) sorts BEFORE U+FB33 (0xFB33).
    add("positive", cl_ij, q_ij, '{"\\ufb33":1,"\\ud83d\\ude00":2,"a":3,"\\u00e9":4}',
        {"status": "ok", "value": {"bytes": jcs_hex({"a": 3, "\u00e9": 4, "\U0001f600": 2, "\ufb33": 1})}})

    # RFC 8785 string escaping: control chars \b\f\n\r\t, \u0000, \u000b, \u001f, unescaped solidus, literal UTF-8.
    add("positive", cl_jcs, q_jcs,
        '{"s":"\\u0041\\/\\b\\f\\n\\r\\t\\u0000\\u000B\\u001F\\u00e9\\ud83d\\ude00\\"\\\\"}',
        {"status": "ok", "value": {"bytes": jcs_hex({"s": 'A/\b\f\n\r\t\x00\x0b\x1f\u00e9\U0001f600"\\'})}})

    # Escaped ASCII key becomes plain ASCII key and sorts accordingly.
    add("positive", cl_jcs, q_jcs, '{"\\u0062":1,"a":2}',
        {"status": "ok", "value": {"bytes": jcs_hex({"a": 2, "b": 1})}})

    # Empty object and empty array.
    add("positive", cl_jcs, q_jcs, '{"arr":[],"obj":{}}',
        {"status": "ok", "value": {"bytes": jcs_hex({"arr": [], "obj": {}})}})

    # Safe integer boundaries 0, -1, 2^53 - 1, -(2^53 - 1).
    add("positive", cl_ij, q_ij, '{"max":9007199254740991,"min":-9007199254740991,"zero":0}',
        {"status": "ok", "value": {"bytes": jcs_hex({"max": 9007199254740991, "min": -9007199254740991, "zero": 0})}})

    # Open: integer 2^53 in standalone canonical (exact in IEEE 754 double / RFC 8785, outside I-JSON safe range).
    add("unresolved", cl_ij, q_ij, '{"n":9007199254740992}',
        open_text="RFC 8785 serializes 2^53 as 9007199254740992, while I-JSON validation rejects integers outside [-(2^53)+1, (2^53)-1].",
        allow=[
            {"status": "ok", "value": {"bytes": b'{"n":9007199254740992}'.hex()}},
            {"status": "refused", "class": ["MALFORMED"]},
        ])

    # Open: float 1.0 in standalone canonical (RFC 8785 yields 1; pilot no-floats rule in canonical refuses).
    add("unresolved", cl_pilot, q_pilot, '{"n":1.0}',
        open_text="General RFC 8785 serializes 1.0 as 1, while applying the pilot no-floats rule inside canonical refuses it.",
        allow=[
            {"status": "ok", "value": {"bytes": b'{"n":1}'.hex()}},
            {"status": "refused", "class": ["MALFORMED"]},
        ])

    # Open: exponent 1e3 in standalone canonical.
    add("unresolved", cl_pilot, q_pilot, '{"n":1e3}',
        open_text="General RFC 8785 serializes 1e3 as 1000, while applying the pilot no-floats rule inside canonical refuses it.",
        allow=[
            {"status": "ok", "value": {"bytes": b'{"n":1000}'.hex()}},
            {"status": "refused", "class": ["MALFORMED"]},
        ])

    # Open: fractional float 1.5 in standalone canonical.
    add("unresolved", cl_pilot, q_pilot, '{"n":1.5}',
        open_text="General RFC 8785 serializes 1.5 as 1.5, while applying the pilot no-floats rule inside canonical refuses it.",
        allow=[
            {"status": "ok", "value": {"bytes": b'{"n":1.5}'.hex()}},
            {"status": "refused", "class": ["MALFORMED"]},
        ])

    # Open: -0 in standalone canonical.
    add("unresolved", cl_ij, q_ij, '{"n":-0}',
        open_text="RFC 8785 normalizes -0 to 0, while a strict integer-only pilot canonicalizer may refuse -0.",
        allow=[
            {"status": "ok", "value": {"bytes": b'{"n":0}'.hex()}},
            {"status": "refused", "class": ["MALFORMED"]},
        ])

    # Duplicate key in canonical: pilot and I-JSON reject duplicate keys.
    add("negative", cl_pilot, q_pilot, '{"a":1,"a":2}',
        {"status": "refused", "class": ["MALFORMED"]})

    # Duplicate key hidden by unicode escape.
    add("negative", cl_pilot, q_pilot, '{"a":1,"\\u0061":2}',
        {"status": "refused", "class": ["MALFORMED"]})

    # Lone high surrogate forbidden by I-JSON / RFC 8785.
    add("negative", cl_ij, q_ij, '{"s":"\\ud800"}',
        {"status": "refused", "class": ["MALFORMED"]})

    # Invalid JSON syntax: trailing comma, truncated, NaN, trailing tokens.
    add("negative", cl_jcs, q_jcs, '{"a":1,}',
        {"status": "refused", "class": ["MALFORMED"]})

    add("negative", cl_jcs, q_jcs, '{"a":',
        {"status": "refused", "class": ["MALFORMED"]})

    add("negative", cl_jcs, q_jcs, '{"a":NaN}',
        {"status": "refused", "class": ["MALFORMED"]})

    add("negative", cl_jcs, q_jcs, '{"a":1} {"b":2}',
        {"status": "refused", "class": ["MALFORMED"]})

    return c


# ---------------------------------------------------------------------------
# 2. offer.json
# ---------------------------------------------------------------------------
def build_offer():
    c = []
    n = 0

    def add(kind, clause, quote, raw, expect=None, open_text=None, allow=None):
        nonlocal n
        n += 1
        c.append(case(f"OFF-{n:03d}", kind, clause, quote, "offer.check", {"raw": raw}, expect, open_text, allow))

    cl_s2 = "PROFILE.md section 2"
    cl_pilot = "PROFILE.md section 2, paragraph after table"
    cl_wd = "PROFILE.md section 2, Updates and withdrawal"
    cl_role = "PROFILE.md section 2, table row Transport, endpoint and effect"
    cl_seq = "PROFILE.md section 2, table row Sequence and expiry"
    cl_spon = "PROFILE.md section 2, table row Sponsorship"
    cl_rails = "PROFILE.md section 2, table row Rails"
    cl_ops = "PROFILE.md section 2, table row Operations"

    q_pilot = "The pilot rejects extra fields, duplicate keys, floats, ambiguous identifiers, credentials in URLs, non-HTTPS locators and unknown critical versions."
    q_id = "Identifiers are 1–256 printable non-space ASCII characters."
    q_cnt = "Counters use safe unsigned JSON integers."
    q_exp = "Exponent is 0–18, exactly 6 for KNC-GENESIS."
    q_lim = "Each offer carries at most 16 unique rail tuples and at most 32 distinct identifiers per operation or issuer list."
    q_role = "A service or adapter declares `observe` or `execute`. A settlement operator declares `settle`."
    q_tr = "`MCP`, `A2A` and `HTTPS` are adapter choices over an authorized HTTPS endpoint in this pilot."
    q_seq = "Positive monotone sequence per (issuer, role, capability, audience). Expiry is exclusive integer Unix seconds."
    q_spon = "Explicit Boolean."
    q_rails = "An empty list on a service means no fee for this offering. It cannot authorize a later charge."
    q_ops = "A service names required operations and nonempty accepted issuer set. A settlement operator advertises supported operations with an empty allowed-issuer list. Include status and reconciliation."
    q_wd = "The signed tombstone body contains only profile, issuer, role, capability, audience, a higher sequence and `withdrawn: true`."

    # --- Positive baselines ---
    add("positive", cl_s2, "A single advertisement has the body below plus exactly one `signature` string.",
        raw_json(base_offer()), {"status": "ok", "value": {"kind": "offer", "body": {"issuer": "demo:service", "sequence": 1}}})

    add("positive", cl_rails, q_rails,
        raw_json(base_offer(rails=[])), {"status": "ok", "value": {"kind": "offer", "body": {"rails": []}}})

    add("positive", cl_ops, q_ops,
        raw_json(base_settlement()), {"status": "ok", "value": {"kind": "offer", "body": {"role": "settlement", "effect": "settle"}}})

    add("positive", cl_wd, q_wd,
        raw_json(base_withdrawal()), {"status": "ok", "value": {"kind": "withdrawal", "body": {"sequence": 2, "withdrawn": True}}})

    # Transports MCP and A2A.
    add("positive", cl_role, q_tr,
        raw_json(base_offer(transport="MCP")), {"status": "ok", "value": {"kind": "offer", "body": {"transport": "MCP"}}})
    add("positive", cl_role, q_tr,
        raw_json(base_offer(transport="A2A")), {"status": "ok", "value": {"kind": "offer", "body": {"transport": "A2A"}}})

    # Role against effect: all 9 combinations (service+observe and settlement+settle already covered above).
    add("positive", cl_role, q_role,
        raw_json(base_offer(role="service", effect="execute")), {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_role, q_role,
        raw_json(base_offer(role="service", effect="settle")), {"status": "refused", "class": ["MALFORMED"]})
    add("positive", cl_role, q_role,
        raw_json(base_offer(role="adapter", effect="observe")), {"status": "ok", "value": {"kind": "offer"}})
    add("positive", cl_role, q_role,
        raw_json(base_offer(role="adapter", effect="execute")), {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_role, q_role,
        raw_json(base_offer(role="adapter", effect="settle")), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_role, q_role,
        raw_json(base_settlement(effect="observe")), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_role, q_role,
        raw_json(base_settlement(effect="execute")), {"status": "refused", "class": ["MALFORMED"]})

    # Unknown role, effect, transport.
    add("negative", "PROFILE.md section 2, table row Issuer, audience, capability and role",
        "Use `service`, `adapter` or `settlement` and a nonexclusive capability identifier.",
        raw_json(base_offer(role="oracle")), {"status": "refused", "class": ["UNSUPPORTED", "MALFORMED"]})
    add("negative", cl_role, q_role,
        raw_json(base_offer(effect="delete")), {"status": "refused", "class": ["UNSUPPORTED", "MALFORMED"]})
    add("negative", cl_role, q_tr,
        raw_json(base_offer(transport="GRPC")), {"status": "refused", "class": ["UNSUPPORTED", "MALFORMED"]})

    # Unknown critical version / profile.
    add("negative", cl_pilot, q_pilot,
        raw_json(base_offer(profile="WWAP-SERVICE/0.2")), {"status": "refused", "class": ["UNSUPPORTED"]})
    add("negative", cl_pilot, q_pilot,
        raw_json(base_offer(profile="WWAP-OTHER/0.1")), {"status": "refused", "class": ["UNSUPPORTED"]})
    add("negative", cl_pilot, q_pilot,
        raw_json(base_withdrawal(profile="WWAP-SERVICE/0.2")), {"status": "refused", "class": ["UNSUPPORTED"]})

    # Missing required fields (offer top-level, rail sub-field, withdrawal).
    add("negative", cl_s2, "Refuse missing required semantics.", "{}",
        {"status": "refused", "class": ["MALFORMED", "INCOMPLETE"]})
    for field in ["profile", "issuer", "role", "capability", "release", "audience",
                  "sequence", "expires", "transport", "endpoint", "terms", "proof",
                  "effect", "sponsored", "rails"]:
        o = base_offer()
        del o[field]
        add("negative", cl_s2, "Refuse missing required semantics.", raw_json(o),
            {"status": "refused", "class": ["MALFORMED", "INCOMPLETE"]})

    for rfield in ["rail_id", "asset_id", "exponent", "proof_policy", "finality", "operations", "allowed_issuers"]:
        r = base_rail()
        del r[rfield]
        add("negative", cl_rails, "Each alternative binds rail including network/domain, exact asset and exponent, proof policy, finality, operations and allowed issuers.",
            raw_json(base_offer(rails=[r])), {"status": "refused", "class": ["MALFORMED", "INCOMPLETE"]})

    # Explicit null in fields.
    for field in ["issuer", "sequence", "expires", "sponsored", "rails", "endpoint"]:
        o = base_offer(**{field: None})
        add("negative", cl_s2, "Refuse missing required semantics.", raw_json(o),
            {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_rails, "Each alternative binds rail including network/domain, exact asset and exponent, proof policy, finality, operations and allowed issuers.",
        raw_json(base_offer(rails=[None])), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_rails, "Each alternative binds rail including network/domain, exact asset and exponent, proof policy, finality, operations and allowed issuers.",
        raw_json(base_offer(rails=[base_rail(asset_id=None)])), {"status": "refused", "class": ["MALFORMED"]})

    # Empty lists / objects for rails, operations, allowed_issuers.
    add("negative", cl_rails, "Each alternative binds rail including network/domain, exact asset and exponent, proof policy, finality, operations and allowed issuers.",
        raw_json(base_offer(rails=[{}])), {"status": "refused", "class": ["MALFORMED", "INCOMPLETE"]})
    add("negative", cl_ops, q_ops,
        raw_json(base_offer(rails=[base_rail(allowed_issuers=[])])), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_ops, q_ops,
        raw_json(base_settlement(rails=[base_rail(allowed_issuers=["demo:settlement"])])), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_ops, q_ops,
        raw_json(base_offer(rails=[base_rail(operations=[])])), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_ops, q_ops,
        raw_json(base_settlement(rails=[base_rail(operations=[])])), {"status": "refused", "class": ["MALFORMED"]})

    # Open: adapter with empty rails (free adapter).
    add("positive", cl_rails, q_rails,
        raw_json(base_offer(role="adapter", rails=[])),
        open_text="Rails row says an empty list on a service means no fee without stating whether an adapter shares that rule.",
        allow=[
            {"status": "ok", "value": {"kind": "offer", "body": {"role": "adapter", "rails": []}}},
            {"status": "refused", "class": ["MALFORMED"]},
        ])

    # Open: settlement with empty rails.
    add("negative", cl_rails, q_rails,
        raw_json(base_settlement(rails=[])),
        open_text="Rails row explains empty rails only for a service without explicitly banning empty rails on a settlement offer.",
        allow=[
            {"status": "refused", "class": ["MALFORMED"]},
            {"status": "ok", "value": {"kind": "offer", "body": {"role": "settlement", "rails": []}}},
        ])

    # Open: non-empty operations missing status and reconcile.
    add("negative", cl_ops, q_ops,
        raw_json(base_offer(rails=[base_rail(operations=["reserve"])])),
        open_text="Operations row says 'Include status and reconciliation' without naming exact string tokens or stating whether offer.check rejects omissions.",
        allow=[
            {"status": "refused", "class": ["MALFORMED"]},
            {"status": "ok", "value": {"kind": "offer"}},
        ])

    # Unknown / extra fields in offer, rail, withdrawal.
    o_extra = base_offer()
    o_extra["extra"] = "nope"
    add("negative", cl_pilot, q_pilot, raw_json(o_extra), {"status": "refused", "class": ["MALFORMED", "UNSUPPORTED"]})

    r_extra = base_rail()
    r_extra["network"] = "mainnet"
    add("negative", cl_pilot, q_pilot, raw_json(base_offer(rails=[r_extra])),
        {"status": "refused", "class": ["MALFORMED", "UNSUPPORTED"]})

    # Unsigned offer must not contain signature field in offer.check? Open or malformed (extra field).
    o_sig = base_offer()
    o_sig["signature"] = "00" * 64
    add("negative", cl_pilot, q_pilot, raw_json(o_sig), {"status": "refused", "class": ["MALFORMED", "UNSUPPORTED"]})

    # Duplicate keys in offer, rail, withdrawal, and escaped duplicate key.
    raw_dup = raw_json(base_offer())[:-1] + ',"sequence":2}'
    add("negative", cl_pilot, q_pilot, raw_dup, {"status": "refused", "class": ["MALFORMED"]})

    raw_dup_esc = raw_json(base_offer())[:-1] + ',"\\u0073equence":1}'
    add("negative", cl_pilot, q_pilot, raw_dup_esc, {"status": "refused", "class": ["MALFORMED"]})

    raw_rail_dup = raw_json(base_offer()).replace('"exponent":6', '"exponent":6,"exponent":6')
    add("negative", cl_pilot, q_pilot, raw_rail_dup, {"status": "refused", "class": ["MALFORMED"]})

    raw_wd_dup = raw_json(base_withdrawal())[:-1] + ',"withdrawn":true}'
    add("negative", cl_pilot, q_pilot, raw_wd_dup, {"status": "refused", "class": ["MALFORMED"]})

    # Unicode escapes for valid ASCII in keys, identifiers, and URLs (positive!).
    raw_esc_ok = raw_json(base_offer()).replace('"demo:service"', '"demo:\\u0073ervice"').replace(
        '"https://service.example/api"', '"https:\\/\\/service.example\\/api"'
    ).replace('"issuer"', '"\\u0069ssuer"')
    add("positive", cl_pilot, q_id, raw_esc_ok,
        {"status": "ok", "value": {"kind": "offer", "body": {"issuer": "demo:service", "endpoint": "https://service.example/api"}}})

    # Non-ASCII, space, control, and invisible characters in identifiers across fields.
    bad_ids = [
        ("issuer", ""),
        ("issuer", "demo service"),
        ("capability", "cap\tname"),
        ("release", "v1\n"),
        ("audience", "demo\u0000a"),
        ("terms", "terms\u007fv1"),
        ("proof", "caf\u00e9"),
        ("issuer", "demo:\u200bservice"),
        ("capability", "\ufefftemporal-standing.examine"),
        ("release", "v1\u202e2"),
        ("audience", "demo\u00a0a"),
        ("terms", "terms-\U0001f600"),
    ]
    for field, val in bad_ids:
        add("negative", cl_pilot, q_id, raw_json(base_offer(**{field: val})),
            {"status": "refused", "class": ["MALFORMED"]})

    # Non-ASCII and invisible chars inside rail identifiers.
    for rfield, val in [
        ("rail_id", "rail\u200bid"),
        ("asset_id", "KNC\u00e9"),
        ("proof_policy", "book v1"),
        ("finality", "booked\u0000"),
    ]:
        add("negative", cl_pilot, q_id, raw_json(base_offer(rails=[base_rail(**{rfield: val})])),
            {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_pilot, q_id, raw_json(base_offer(rails=[base_rail(operations=["status", "reconcile", "op\u200b1"])])),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_pilot, q_id, raw_json(base_offer(rails=[base_rail(allowed_issuers=["demo:\u00e9"])])),
        {"status": "refused", "class": ["MALFORMED"]})

    # Identifier lengths: 1, 256 (positive), 257 (negative).
    add("positive", cl_pilot, q_id, raw_json(base_offer(issuer="a", capability="b", release="c", audience="d", terms="e", proof="f")),
        {"status": "ok", "value": {"kind": "offer"}})
    id256 = "x" * 256
    id257 = "x" * 257
    add("positive", cl_pilot, q_id, raw_json(base_offer(issuer=id256, capability=id256, release=id256, audience=id256, terms=id256, proof=id256)),
        {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_pilot, q_id, raw_json(base_offer(issuer=id257)),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_pilot, q_id, raw_json(base_offer(capability=id257)),
        {"status": "refused", "class": ["MALFORMED"]})
    add("positive", cl_pilot, q_id, raw_json(base_offer(rails=[base_rail(rail_id=id256, asset_id=id256, exponent=2, proof_policy=id256, finality=id256, operations=["status", "reconcile", id256], allowed_issuers=[id256])])),
        {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_pilot, q_id, raw_json(base_offer(rails=[base_rail(rail_id=id257)])),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_pilot, q_id, raw_json(base_offer(rails=[base_rail(operations=["status", "reconcile", id257])])),
        {"status": "refused", "class": ["MALFORMED"]})

    # Sequence 0, 1, 2^53 - 1, 2^53, negative; expires 2^53 - 1, 2^53, negative, 0.
    add("negative", cl_seq, q_seq, raw_json(base_offer(sequence=0)), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_seq, q_seq, raw_json(base_offer(sequence=-1)), {"status": "refused", "class": ["MALFORMED"]})
    add("positive", cl_pilot, q_cnt, raw_json(base_offer(sequence=9007199254740991, expires=9007199254740991)),
        {"status": "ok", "value": {"kind": "offer", "body": {"sequence": 9007199254740991, "expires": 9007199254740991}}})
    add("negative", cl_pilot, q_cnt, raw_json(base_offer(sequence=9007199254740992)),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_pilot, q_cnt, raw_json(base_offer(expires=9007199254740992)),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_pilot, q_cnt, raw_json(base_offer(expires=-1)),
        {"status": "refused", "class": ["MALFORMED"]})

    # Open: expires == 0 (unsigned safe integer, already expired).
    add("positive", cl_seq, q_seq, raw_json(base_offer(expires=0)),
        open_text="Expiry is an unsigned integer in Unix seconds, leaving open whether expires: 0 is accepted as valid syntax or refused as non-positive.",
        allow=[
            {"status": "ok", "value": {"kind": "offer", "body": {"expires": 0}}},
            {"status": "refused", "class": ["MALFORMED"]},
        ])

    # Floats: 1.5 unambiguously refused; 1.0 and 1e3 open (lexical float vs numeric integer).
    add("negative", cl_pilot, q_pilot, raw_json(base_offer()).replace('"sequence":1', '"sequence":1.5'),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_pilot, q_pilot, raw_json(base_offer()).replace('"sequence":1', '"sequence":1.0'),
        open_text="PROFILE.md rejects floats without stating whether integer-valued float syntax like 1.0 is rejected lexically or accepted as integer 1.",
        allow=[
            {"status": "refused", "class": ["MALFORMED"]},
            {"status": "ok", "value": {"kind": "offer", "body": {"sequence": 1}}},
        ])
    add("negative", cl_pilot, q_pilot, raw_json(base_offer()).replace('"expires":2000000000', '"expires":1e3'),
        open_text="PROFILE.md rejects floats without stating whether exponent notation like 1e3 is rejected lexically or accepted as integer 1000.",
        allow=[
            {"status": "refused", "class": ["MALFORMED"]},
            {"status": "ok", "value": {"kind": "offer", "body": {"expires": 1000}}},
        ])
    add("negative", cl_pilot, q_pilot, raw_json(base_offer()).replace('"exponent":6', '"exponent":6.0'),
        open_text="PROFILE.md rejects floats without stating whether 6.0 in exponent is rejected lexically or accepted as integer 6.",
        allow=[
            {"status": "refused", "class": ["MALFORMED"]},
            {"status": "ok", "value": {"kind": "offer"}},
        ])

    # Numbers as text, booleans as numbers, booleans for numbers.
    add("negative", cl_pilot, q_cnt, raw_json(base_offer(sequence="1")), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_pilot, q_cnt, raw_json(base_offer(expires="2000000000")), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_pilot, q_exp, raw_json(base_offer(rails=[base_rail(exponent="6")])), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_spon, q_spon, raw_json(base_offer(sponsored=0)), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_spon, q_spon, raw_json(base_offer(sponsored=1)), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_spon, q_spon, raw_json(base_offer(sponsored="false")), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_pilot, q_cnt, raw_json(base_offer(sequence=True)), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_pilot, q_cnt, raw_json(base_offer(expires=True)), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_pilot, q_exp, raw_json(base_offer(rails=[base_rail(asset_id="fiat:JPY", exponent=False)])), {"status": "refused", "class": ["MALFORMED"]})

    # Exponents: 0, 18 (positive), 19, -1 (negative), KNC-GENESIS with 6 (covered) vs 0 and 8 (negative).
    add("positive", cl_pilot, q_exp, raw_json(base_offer(rails=[base_rail(asset_id="fiat:JPY", exponent=0)])),
        {"status": "ok", "value": {"kind": "offer"}})
    add("positive", cl_pilot, q_exp, raw_json(base_offer(rails=[base_rail(asset_id="asset:ETH", exponent=18)])),
        {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_pilot, q_exp, raw_json(base_offer(rails=[base_rail(asset_id="asset:ETH", exponent=19)])),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_pilot, q_exp, raw_json(base_offer(rails=[base_rail(asset_id="asset:ETH", exponent=-1)])),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_pilot, q_exp, raw_json(base_offer(rails=[base_rail(asset_id="KNC-GENESIS", exponent=8)])),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_pilot, q_exp, raw_json(base_offer(rails=[base_rail(asset_id="KNC-GENESIS", exponent=0)])),
        {"status": "refused", "class": ["MALFORMED"]})

    # 16 vs 17 rails; 32 vs 33 operations; 32 vs 33 allowed_issuers.
    rails16 = [base_rail(rail_id=f"rail-{i}") for i in range(16)]
    rails17 = [base_rail(rail_id=f"rail-{i}") for i in range(17)]
    add("positive", cl_pilot, q_lim, raw_json(base_offer(rails=rails16)), {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_pilot, q_lim, raw_json(base_offer(rails=rails17)), {"status": "refused", "class": ["MALFORMED"]})

    ops32 = ["status", "reconcile"] + [f"op-{i}" for i in range(30)]
    ops33 = ["status", "reconcile"] + [f"op-{i}" for i in range(31)]
    add("positive", cl_pilot, q_lim, raw_json(base_offer(rails=[base_rail(operations=ops32)])), {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_pilot, q_lim, raw_json(base_offer(rails=[base_rail(operations=ops33)])), {"status": "refused", "class": ["MALFORMED"]})

    iss32 = [f"demo:settle-{i}" for i in range(32)]
    iss33 = [f"demo:settle-{i}" for i in range(33)]
    add("positive", cl_pilot, q_lim, raw_json(base_offer(rails=[base_rail(allowed_issuers=iss32)])), {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_pilot, q_lim, raw_json(base_offer(rails=[base_rail(allowed_issuers=iss33)])), {"status": "refused", "class": ["MALFORMED"]})

    # Duplicate rails and identifiers (open: reject duplicate vs deduplicate within limit).
    add("negative", cl_pilot, q_lim, raw_json(base_offer(rails=[base_rail(), base_rail()])),
        open_text="PROFILE.md requires at most 16 unique rail tuples without stating whether duplicate rail entries are refused or deduplicated.",
        allow=[
            {"status": "refused", "class": ["MALFORMED"]},
            {"status": "ok", "value": {"kind": "offer"}},
        ])
    add("negative", cl_pilot, q_lim,
        raw_json(base_offer(rails=[base_rail(operations=["status", "reconcile"]), base_rail(operations=["status", "reconcile", "refund"])])),
        open_text="PROFILE.md does not specify whether rail uniqueness is keyed by the 5-tuple (rail, asset, exponent, proof_policy, finality) or the full rail object.",
        allow=[
            {"status": "refused", "class": ["MALFORMED"]},
            {"status": "ok", "value": {"kind": "offer"}},
        ])
    add("negative", cl_pilot, q_lim,
        raw_json(base_offer(rails=[base_rail(operations=["status", "reconcile", "status"])])),
        open_text="PROFILE.md specifies at most 32 distinct identifiers per operation list without stating whether duplicate list elements are refused or allowed.",
        allow=[
            {"status": "refused", "class": ["MALFORMED"]},
            {"status": "ok", "value": {"kind": "offer"}},
        ])
    add("negative", cl_pilot, q_lim,
        raw_json(base_offer(rails=[base_rail(allowed_issuers=["demo:settlement", "demo:settlement"])])),
        open_text="PROFILE.md specifies at most 32 distinct identifiers per issuer list without stating whether duplicate list elements are refused or allowed.",
        allow=[
            {"status": "refused", "class": ["MALFORMED"]},
            {"status": "ok", "value": {"kind": "offer"}},
        ])

    # URL forms, credentials in URL, http, non-HTTPS, invalid URLs.
    add("positive", cl_role, q_tr, raw_json(base_offer(endpoint="https://service.example:8443/v1/examine")),
        {"status": "ok", "value": {"kind": "offer"}})
    add("positive", cl_role, q_tr, raw_json(base_offer(endpoint="https://service.example")),
        {"status": "ok", "value": {"kind": "offer"}})
    add("positive", cl_role, q_tr, raw_json(base_offer(endpoint="https://service.example/api?v=1")),
        open_text="PROFILE.md requires an HTTPS locator without stating whether query strings are permitted in endpoint URLs.",
        allow=[
            {"status": "ok", "value": {"kind": "offer"}},
            {"status": "refused", "class": ["MALFORMED"]},
        ])
    add("negative", cl_role, q_tr, raw_json(base_offer(endpoint="https://service.example/api#frag")),
        open_text="PROFILE.md requires an HTTPS locator without stating whether URL fragments are permitted in endpoint URLs.",
        allow=[
            {"status": "refused", "class": ["MALFORMED"]},
            {"status": "ok", "value": {"kind": "offer"}},
        ])
    add("positive", cl_role, q_tr, raw_json(base_offer(endpoint="HTTPS://service.example/api")),
        open_text="RFC 3986 URL schemes are case-insensitive, while a literal prefix check rejects uppercase HTTPS.",
        allow=[
            {"status": "ok", "value": {"kind": "offer"}},
            {"status": "refused", "class": ["MALFORMED"]},
        ])
    add("negative", cl_pilot, q_pilot, raw_json(base_offer(endpoint="https://service.example/caf\u00e9")),
        open_text="RFC 3986 URIs disallow raw non-ASCII characters, while IRI-lenient URL parsers accept UTF-8 paths.",
        allow=[
            {"status": "refused", "class": ["MALFORMED"]},
            {"status": "ok", "value": {"kind": "offer"}},
        ])
    for bad_url in [
        "http://service.example/api",
        "wss://service.example/api",
        "ftp://service.example/api",
        "/api/v1",
        "https://",
        "https:///nohost",
        "https://user:pass@service.example/api",
        "https://user@service.example/api",
        "https://:pass@service.example/api",
        "https://@service.example/api",
        "https://service.example/a b",
        "https://service.example/\u200b",
    ]:
        add("negative", cl_pilot, q_pilot, raw_json(base_offer(endpoint=bad_url)),
            {"status": "refused", "class": ["MALFORMED"]})

    # Withdrawals: sequence 0, sequence 1, withdrawn: false, extra/missing members, mixed offer+withdrawn.
    add("negative", cl_seq, q_seq, raw_json(base_withdrawal(sequence=0)),
        {"status": "refused", "class": ["MALFORMED"]})
    add("positive", cl_wd, q_wd, raw_json(base_withdrawal(sequence=1)),
        open_text="Tombstone text asks for 'a higher sequence', leaving open whether stateless offer.check accepts sequence 1 or requires sequence >= 2.",
        allow=[
            {"status": "ok", "value": {"kind": "withdrawal", "body": {"sequence": 1, "withdrawn": True}}},
            {"status": "refused", "class": ["MALFORMED"]},
        ])
    add("negative", cl_wd, q_wd, raw_json(base_withdrawal(withdrawn=False)),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_wd, q_wd, raw_json(base_withdrawal(withdrawn="true")),
        {"status": "refused", "class": ["MALFORMED"]})

    for wextra_k, wextra_v in [("expires", 2000000000), ("endpoint", "https://service.example/api"), ("release", "v1"), ("extra", 1)]:
        w = base_withdrawal()
        w[wextra_k] = wextra_v
        add("negative", cl_wd, q_wd, raw_json(w), {"status": "refused", "class": ["MALFORMED", "UNSUPPORTED"]})

    for wmiss in ["profile", "issuer", "role", "capability", "audience", "sequence"]:
        w = base_withdrawal()
        del w[wmiss]
        add("negative", cl_wd, q_wd, raw_json(w), {"status": "refused", "class": ["MALFORMED", "INCOMPLETE"]})

    o_mixed = base_offer()
    o_mixed["withdrawn"] = True
    add("negative", cl_wd, q_wd, raw_json(o_mixed), {"status": "refused", "class": ["MALFORMED", "UNSUPPORTED"]})

    return c


# ---------------------------------------------------------------------------
# 3. signature.json
# ---------------------------------------------------------------------------
def build_signature():
    c = []
    n = 0

    def add(kind, clause, quote, op, inp, expect=None, open_text=None, allow=None):
        nonlocal n
        n += 1
        c.append(case(f"SIG-{n:03d}", kind, clause, quote, op, inp, expect, open_text, allow))

    cl_sig = "PROFILE.md section 2"
    q_si = "Sign the ASCII profile followed by a zero byte and the canonical unsigned body."
    q_auth = "The agreed authentication profile binds the algorithm, verification authority, allowed signer roles, audience, key status and endpoint policy outside this record."
    cl_if = "INTERFACE.md, The authentication profile of the suite"
    q_if_auth = "An issuer without an entry, another role, another audience or another key is `UNAUTHENTIC`."
    q_if_hex = "the signature in lowercase hexadecimal (128 characters)."

    # --- offer.signing_input known exact bytes ---
    std_offer = base_offer()
    add("positive", cl_sig, q_si, "offer.signing_input", {"raw": raw_json(std_offer)},
        {"status": "ok", "value": {"bytes": signing_input_hex(std_offer)}})

    # Uncanonicalized formatting produces identical signing_input bytes.
    pretty_offer = json.dumps(std_offer, indent=2, sort_keys=False)
    add("positive", cl_sig, q_si, "offer.signing_input", {"raw": pretty_offer},
        {"status": "ok", "value": {"bytes": signing_input_hex(std_offer)}})

    # Withdrawal signing_input.
    std_wd = base_withdrawal()
    add("positive", cl_sig, q_si, "offer.signing_input", {"raw": raw_json(std_wd)},
        {"status": "ok", "value": {"bytes": signing_input_hex(std_wd)}})

    # Invalid offer in offer.signing_input -> refused.
    add("negative", cl_sig, "The pilot rejects extra fields, duplicate keys, floats, ambiguous identifiers, credentials in URLs, non-HTTPS locators and unknown critical versions.",
        "offer.signing_input", {"raw": raw_json(base_offer(profile="WWAP-SERVICE/0.2"))},
        {"status": "refused", "class": ["UNSUPPORTED", "MALFORMED"]})

    # --- offer.sign round-trip checks ---
    add("positive", cl_sig, q_si, "offer.sign",
        {"raw": raw_json(std_offer), "secret_key": KEYS["service_a"]["seed"]},
        {"status": "ok", "value": {}})
    add("positive", cl_sig, q_si, "offer.sign",
        {"raw": raw_json(std_wd), "secret_key": KEYS["service_a"]["seed"]},
        {"status": "ok", "value": {}})
    add("negative", cl_if, "`secret_key`: 32-byte seed as hex", "offer.sign",
        {"raw": raw_json(std_offer), "secret_key": "deadbeef"},
        {"status": "refused", "class": ["MALFORMED"]})

    # --- Positive offer.verify ---
    trust_std = base_trust()
    add("positive", cl_sig, q_auth, "offer.verify",
        {"record": sign_ref(std_offer, "service_a"), "trust": trust_std},
        {"status": "ok", "value": {"kind": "offer", "body": {"issuer": "demo:service", "sequence": 1}}})

    add("positive", cl_sig, q_auth, "offer.verify",
        {"record": sign_ref(base_settlement(), "settlement_a"), "trust": trust_std},
        {"status": "ok", "value": {"kind": "offer", "body": {"issuer": "demo:settlement", "role": "settlement"}}})

    add("positive", cl_sig, q_auth, "offer.verify",
        {"record": sign_ref(std_wd, "service_a"), "trust": trust_std},
        {"status": "ok", "value": {"kind": "withdrawal", "body": {"issuer": "demo:service", "sequence": 2, "withdrawn": True}}})

    # Reformatting JSON whitespace/key order after signing still verifies (canonical signing).
    add("positive", cl_sig, q_si, "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "reformat"}]), "trust": trust_std},
        {"status": "ok", "value": {"kind": "offer", "body": {"issuer": "demo:service"}}})

    # Key rotation: issuer has two trusted keys, signed with the second key.
    trust_rot = [
        {"issuer": "demo:service", "public_key": PUB_OTHER_A, "roles": ["service"], "audiences": ["demo"]},
        {"issuer": "demo:service", "public_key": PUB_SERVICE_A, "roles": ["service"], "audiences": ["demo"]},
    ]
    add("positive", cl_sig, q_auth, "offer.verify",
        {"record": sign_ref(std_offer, "service_a"), "trust": trust_rot},
        {"status": "ok", "value": {"kind": "offer", "body": {"issuer": "demo:service"}}})

    # --- Tampering of EACH member after signing ---
    # Give trust broad roles/audiences for demo:service so role/audience tampering tests signature failure specifically.
    trust_wide = [
        {"issuer": "demo:service", "public_key": PUB_SERVICE_A, "roles": ["service", "adapter"], "audiences": ["demo", "demo2"]},
        {"issuer": "demo:service-b", "public_key": PUB_SERVICE_A, "roles": ["service"], "audiences": ["demo"]},
    ]
    tamper_offer = base_offer(rails=[base_rail(asset_id="fiat:USD", exponent=2)])

    offer_tampers = [
        ("profile", ["profile"], "WWAP-SERVICE/0.2", ["UNAUTHENTIC", "UNSUPPORTED", "MALFORMED"]),
        ("issuer", ["issuer"], "demo:service-b", ["UNAUTHENTIC"]),
        ("role", ["role"], "adapter", ["UNAUTHENTIC"]),
        ("capability", ["capability"], "other.cap", ["UNAUTHENTIC"]),
        ("release", ["release"], "v2", ["UNAUTHENTIC"]),
        ("audience", ["audience"], "demo2", ["UNAUTHENTIC"]),
        ("sequence", ["sequence"], 2, ["UNAUTHENTIC"]),
        ("expires", ["expires"], 2000000001, ["UNAUTHENTIC"]),
        ("transport", ["transport"], "MCP", ["UNAUTHENTIC"]),
        ("endpoint", ["endpoint"], "https://evil.example/api", ["UNAUTHENTIC"]),
        ("terms", ["terms"], "terms-v2", ["UNAUTHENTIC"]),
        ("proof", ["proof"], "proof-v2", ["UNAUTHENTIC"]),
        ("effect", ["effect"], "execute", ["UNAUTHENTIC"]),
        ("sponsored", ["sponsored"], True, ["UNAUTHENTIC"]),
        ("rails (cleared)", ["rails"], [], ["UNAUTHENTIC"]),
        ("rails[0].rail_id", ["rails", 0, "rail_id"], "clearing-2", ["UNAUTHENTIC"]),
        ("rails[0].asset_id", ["rails", 0, "asset_id"], "fiat:EUR", ["UNAUTHENTIC"]),
        ("rails[0].exponent", ["rails", 0, "exponent"], 4, ["UNAUTHENTIC"]),
        ("rails[0].proof_policy", ["rails", 0, "proof_policy"], "book-v2", ["UNAUTHENTIC"]),
        ("rails[0].finality", ["rails", 0, "finality"], "final", ["UNAUTHENTIC"]),
        ("rails[0].operations", ["rails", 0, "operations"], ["status", "reconcile"], ["UNAUTHENTIC"]),
        ("rails[0].allowed_issuers", ["rails", 0, "allowed_issuers"], ["demo:settlement-b"], ["UNAUTHENTIC"]),
    ]
    for _label, path, new_val, classes in tamper_offer_list if False else offer_tampers:
        add("negative", cl_sig, q_si, "offer.verify",
            {"record": sign_ref(tamper_offer, "service_a", patch=[{"op": "set", "path": path, "value": new_val}]),
             "trust": trust_wide},
            {"status": "refused", "class": classes})

    # Tampering withdrawal fields after signing.
    for path, new_val in [
        (["sequence"], 3),
        (["capability"], "other.cap"),
        (["audience"], "demo2"),
    ]:
        add("negative", cl_sig, q_si, "offer.verify",
            {"record": sign_ref(std_wd, "service_a", patch=[{"op": "set", "path": path, "value": new_val}]),
             "trust": trust_wide},
            {"status": "refused", "class": ["UNAUTHENTIC"]})

    # Signature corruption, truncation, missing, duplicate, uppercase.
    add("negative", cl_sig, q_si, "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "flip_sig"}]), "trust": trust_std},
        {"status": "refused", "class": ["UNAUTHENTIC"]})
    add("negative", cl_if, q_if_hex, "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "truncate_sig", "len": 64}]), "trust": trust_std},
        {"status": "refused", "class": ["UNAUTHENTIC", "MALFORMED"]})
    add("negative", cl_sig, "A single advertisement has the body below plus exactly one `signature` string.",
        "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "delete", "path": ["signature"]}]), "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED", "UNAUTHENTIC", "INCOMPLETE"]})
    add("negative", cl_sig, "The pilot rejects extra fields, duplicate keys, floats, ambiguous identifiers, credentials in URLs, non-HTTPS locators and unknown critical versions.",
        "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "replace_raw", "old": '"signature":', "new": '"signature":"' + ("00" * 64) + '","signature":'}]),
         "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]})

    # Open: uppercase hexadecimal signature.
    add("negative", cl_if, q_if_hex, "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "upper_sig"}]), "trust": trust_std},
        open_text="INTERFACE.md specifies lowercase hexadecimal for signatures while PROFILE.md leaves encoding to the authentication profile, so a case-insensitive hex parser may accept uppercase.",
        allow=[
            {"status": "refused", "class": ["MALFORMED", "UNAUTHENTIC"]},
            {"status": "ok", "value": {"kind": "offer"}},
        ])

    # --- Wrong key, untrusted issuer, wrong role, wrong audience ---
    add("negative", cl_if, q_if_auth, "offer.verify",
        {"record": sign_ref(std_offer, "service_b"), "trust": trust_std},
        {"status": "refused", "class": ["UNAUTHENTIC"]})
    add("negative", cl_if, q_if_auth, "offer.verify",
        {"record": sign_ref(std_offer, "service_a"), "trust": []},
        {"status": "refused", "class": ["UNAUTHENTIC"]})
    add("negative", cl_if, q_if_auth, "offer.verify",
        {"record": sign_ref(std_offer, "service_a"),
         "trust": [{"issuer": "demo:service", "public_key": PUB_SERVICE_A, "roles": ["settlement"], "audiences": ["demo"]}]},
        {"status": "refused", "class": ["UNAUTHENTIC"]})
    add("negative", cl_if, q_if_auth, "offer.verify",
        {"record": sign_ref(std_offer, "service_a"),
         "trust": [{"issuer": "demo:service", "public_key": PUB_SERVICE_A, "roles": ["service"], "audiences": ["other-aud"]}]},
        {"status": "refused", "class": ["UNAUTHENTIC"]})

    # --- Another domain string ---
    # 1. Valid RFC 8032 signature by service_a over the empty message (not WWAP-SERVICE/0.1\x00 + JCS(body)).
    wrong_domain_rec = dict(std_offer)
    wrong_domain_rec["signature"] = KEYS["service_a"]["signature"]
    add("negative", cl_sig, q_si, "offer.verify",
        {"record": raw_json(wrong_domain_rec), "trust": trust_std},
        {"status": "refused", "class": ["UNAUTHENTIC"]})

    # 2. Signed with WWAP-SERVICE/0.1, profile patched to another domain string "WWAP-OTHER/0.1".
    add("negative", cl_sig, q_si, "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "set", "path": ["profile"], "value": "WWAP-OTHER/0.1"}]),
         "trust": trust_std},
        {"status": "refused", "class": ["UNAUTHENTIC", "UNSUPPORTED", "MALFORMED"]})

    rfc_vectors = [
        {
            "source": "from RFC 8032",
            "vector": KEYS[k]["rfc8032_vector"],
            "key_name": k,
            "seed": KEYS[k]["seed"],
            "public_key": KEYS[k]["public_key"],
            "message_hex": KEYS[k]["message"],
            "signature_hex": KEYS[k]["signature"],
        }
        for k in ["service_a", "settlement_a", "service_b", "other_a"]
    ]
    return c, rfc_vectors


# ---------------------------------------------------------------------------
# 4. directory.json
# ---------------------------------------------------------------------------
def build_directory():
    c = []
    n = 0
    NOW = 1999999000
    EXP = 2000000000
    TRUST = base_trust()

    def base_query(**over):
        q = {
            "role": "service",
            "capability": "temporal-standing.examine",
            "audience": "demo",
        }
        q.update(over)
        return q

    def cand_paid(issuer="demo:service", seq=1, release="v1", settler="demo:settlement",
                  sseq=1, rail=None, sponsored=False):
        if rail is None:
            rail = {
                "rail_id": "clearing",
                "asset_id": "KNC-GENESIS",
                "exponent": 6,
                "proof_policy": "book-v1",
                "finality": "booked",
            }
        return {
            "issuer": issuer,
            "sequence": seq,
            "release": release,
            "settler": settler,
            "settler_sequence": sseq,
            "rail": rail,
            "sponsored": sponsored,
        }

    def cand_free(issuer="demo:service", seq=1, release="v1", sponsored=False):
        return {
            "issuer": issuer,
            "sequence": seq,
            "release": release,
            "settler": None,
            "settler_sequence": None,
            "rail": None,
            "sponsored": sponsored,
        }

    def add(kind, clause, quote, steps, query, now=NOW, trust=None, expect=None, open_text=None, allow=None, op="directory.run"):
        nonlocal n
        n += 1
        inp = {"now": now, "trust": TRUST if trust is None else trust, "steps": steps}
        if op == "directory.run":
            inp["query"] = query
        c.append(case(f"DIR-{n:03d}", kind, clause, quote, op, inp, expect, open_text, allow))

    cl_exp = "PROFILE.md section 2, table row Sequence and expiry"
    q_exp = "Expiry is exclusive integer Unix seconds."
    cl_upd = "PROFILE.md section 2, Updates and withdrawal"
    q_no_restore = "A stale mirror, expired successor, unsupported signed successor in this profile or withdrawal MUST NOT restore a predecessor."
    q_conflict = "Quarantine divergent bodies at the same sequence. Repeated signatures on one body count once. Resolve by authenticated forward correction under the conflict policy."
    q_restart = "Keep the latest authenticated sequence and conflicts through restart."
    cl_join = "PROFILE.md section 3, step 3"
    q_join = "For each paid candidate join only matching tuples of rail, asset, exponent, proof policy and finality. Intersect the caller and seller issuer sets. Require the settler to cover the union of required operations."
    q_free = "For a free path check that the caller does not require a paid facility."
    cl_spon = "INTERFACE.md, directory.run; README.md SD-03"
    q_spon = "Paid placement, sponsorship, affiliation, empirical performance and uncertainty MUST stay distinguishable"
    cl_if = "INTERFACE.md, directory.run"

    svc1 = base_offer(sequence=1, expires=EXP)
    set1 = base_settlement(sequence=1, expires=EXP)
    free1 = base_offer(sequence=1, expires=EXP, rails=[])

    # --- 1. Expiry: 1 second before, at, and after (service and settler, plus clock advance) ---
    add("positive", cl_exp, q_exp,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(), now=EXP - 1,
        expect={"status": "ok", "value": {"candidates": [cand_paid()], "complete": True}})

    add("negative", cl_exp, q_exp,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(), now=EXP,
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_exp, q_exp,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(), now=EXP + 1,
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # Settler expires while service is still live.
    svc_long = base_offer(sequence=1, expires=EXP + 100)
    add("negative", cl_exp, q_exp,
        [{"ingest": sign_ref(svc_long, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(), now=EXP,
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # Clock advance step crosses expiry boundary.
    add("negative", cl_exp, q_exp,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"now": EXP}],
        base_query(), now=EXP - 1,
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # --- 2. Order of arrival ---
    svc2 = base_offer(sequence=2, release="v2", expires=EXP)
    add("positive", cl_upd, q_no_restore,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc2, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_paid(seq=2, release="v2")], "complete": True}})

    add("positive", cl_upd, q_no_restore,
        [{"ingest": sign_ref(svc2, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_paid(seq=2, release="v2")], "complete": True}})

    # --- 3. Two mirrors with same record, and repeated signatures on one body ---
    add("positive", cl_upd, q_conflict,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc1, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_paid()], "complete": True}})

    # Same body signed by two different valid keys of the same issuer -> counts once, not conflict.
    trust_two_keys = TRUST + [
        {"issuer": "demo:service", "public_key": PUB_OTHER_A, "roles": ["service"], "audiences": ["demo"]}
    ]
    add("positive", cl_upd, q_conflict,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(free1, "other_a"), "source": "mirror-b"}],
        base_query(), trust=trust_two_keys,
        expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}})

    # --- 4. Two bodies at one sequence and their correction ---
    svc1_alt = base_offer(sequence=1, release="v1-alt", expires=EXP)
    add("unresolved", cl_upd, q_conflict,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc1_alt, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": False}})

    # Conflict between offer at seq 2 and withdrawal at seq 2.
    wd2 = base_withdrawal(sequence=2)
    add("unresolved", cl_upd, q_conflict,
        [{"ingest": sign_ref(svc2, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(wd2, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": False}})

    # Conflict at seq 1 followed by authenticated forward correction at seq 2.
    add("unresolved", cl_upd, q_conflict,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc1_alt, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(svc2, "service_a"), "source": "mirror-c"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        open_text="PROFILE.md says to resolve conflicts by authenticated forward correction under the conflict policy without fixing a default policy for whether seq 2 clears quarantine and sets complete: true.",
        allow=[
            {"status": "ok", "value": {"candidates": [cand_paid(seq=2, release="v2")], "complete": True}},
            {"status": "ok", "value": {"candidates": [cand_paid(seq=2, release="v2")], "complete": False}},
            {"status": "ok", "value": {"candidates": [], "complete": False}},
        ])

    # Conflict on sibling issuer (same capability/audience): good issuer returned, complete is false.
    svc_b1 = base_offer(issuer="demo:service-b", sequence=1, release="vb1", expires=EXP, rails=[])
    add("unresolved", cl_if, "`complete` is false when a known gap or conflict could hide a candidate.",
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(base_offer(sequence=1, release="v1-alt", expires=EXP, rails=[]), "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(svc_b1, "service_b"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_free(issuer="demo:service-b", release="vb1")], "complete": False}})

    # Conflict on unrelated capability does NOT taint complete for this query.
    other_cap_a = base_offer(capability="other.cap", sequence=1, release="o1", expires=EXP, rails=[])
    other_cap_b = base_offer(capability="other.cap", sequence=1, release="o2", expires=EXP, rails=[])
    add("positive", cl_if, "`complete` is false when a known gap or conflict could hide a candidate.",
        [{"ingest": sign_ref(other_cap_a, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(other_cap_b, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}})

    # --- 5. Stale mirror after withdrawal ---
    add("negative", cl_upd, q_no_restore,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(wd2, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(svc1, "service_a"), "source": "mirror-c"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # Withdrawal arrives BEFORE stale offer.
    add("negative", cl_upd, q_no_restore,
        [{"ingest": sign_ref(wd2, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # Open: higher sequence (seq 3) after withdrawal at seq 2.
    svc3 = base_offer(sequence=3, release="v3", expires=EXP, rails=[])
    add("positive", cl_upd, q_no_restore,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(wd2, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(svc3, "service_a"), "source": "mirror-c"}],
        base_query(),
        open_text="PROFILE.md forbids a withdrawal from restoring a predecessor without stating whether a higher sequence after a withdrawal republishes the service or remains permanently withdrawn.",
        allow=[
            {"status": "ok", "value": {"candidates": [cand_free(seq=3, release="v3")], "complete": True}},
            {"status": "ok", "value": {"candidates": [], "complete": True}},
        ])

    # --- 6. Unsupported / incompatible successor ---
    # 6a. Valid seq 2 that changes effect/terms so it no longer matches query: must not restore seq 1.
    svc2_exec = base_offer(sequence=2, release="v2", effect="execute", expires=EXP, rails=[])
    add("negative", cl_upd, q_no_restore,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc2_exec, "service_a"), "source": "mirror-b"}],
        base_query(effect="observe"),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # 6b. Unsupported signed successor in this profile (unknown transport QUIC at seq 2).
    # Note: offer.sign may refuse to sign an unsupported body; runner handles that explicitly.
    svc2_unsup = base_offer(sequence=2, release="v2", transport="QUIC", expires=EXP, rails=[])
    add("unresolved", cl_upd, q_no_restore,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc2_unsup, "service_a"), "source": "mirror-b"}],
        base_query(),
        open_text="An unsupported signed successor must not restore seq 1, leaving open whether complete becomes false due to the unsupported successor or stays true.",
        allow=[
            {"status": "ok", "value": {"candidates": [], "complete": False}},
            {"status": "ok", "value": {"candidates": [], "complete": True}},
        ])

    # --- 7. Expired successor ---
    svc2_exp = base_offer(sequence=2, release="v2", expires=NOW - 10, rails=[])
    add("negative", cl_upd, q_no_restore,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc2_exp, "service_a"), "source": "mirror-b"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # Expired successor arrives first, then live predecessor arrives later.
    add("negative", cl_upd, q_no_restore,
        [{"ingest": sign_ref(svc2_exp, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # --- 8. Restart between steps ---
    add("positive", cl_upd, q_restart,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"restart": True},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"},
         {"restart": True}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_paid()], "complete": True}})

    # Tombstone survives restart and blocks stale replay.
    add("negative", cl_upd, q_restart,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(wd2, "service_a"), "source": "mirror-b"},
         {"restart": True},
         {"ingest": sign_ref(free1, "service_a"), "source": "mirror-c"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # Conflict survives restart.
    add("unresolved", cl_upd, q_restart,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc1_alt, "service_a"), "source": "mirror-b"},
         {"restart": True},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": False}})

    # Expired successor survives restart and blocks stale replay.
    add("negative", cl_upd, q_restart,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc2_exp, "service_a"), "source": "mirror-b"},
         {"restart": True},
         {"ingest": sign_ref(free1, "service_a"), "source": "mirror-c"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # Refused (untrusted/tampered) record does not end the run or supersede seq 1.
    add("positive", cl_if, "A refused record does not end the run.",
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(base_offer(sequence=2, release="v2", expires=EXP, rails=[]), "service_b"), "source": "evil"},
         {"ingest": sign_ref(base_offer(sequence=2, release="v2", expires=EXP, rails=[]), "service_a", patch=[{"op": "flip_sig"}]), "source": "evil"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}})

    # --- 9. Settlement matching: each of 7 dimensions changed on its own ---
    # 9a. rail_id mismatch.
    add("negative", cl_join, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(base_settlement(rails=[base_rail(rail_id="clearing-v2", allowed_issuers=[])]), "settlement_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # 9b. asset_id mismatch.
    add("negative", cl_join, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(base_settlement(rails=[base_rail(asset_id="KNC-OTHER", allowed_issuers=[])]), "settlement_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # 9c. exponent mismatch (fiat:USD exp 6 vs exp 2).
    svc_usd6 = base_offer(rails=[base_rail(asset_id="fiat:USD", exponent=6)])
    set_usd2 = base_settlement(rails=[base_rail(asset_id="fiat:USD", exponent=2, allowed_issuers=[])])
    add("negative", cl_join, q_join,
        [{"ingest": sign_ref(svc_usd6, "service_a"), "source": "m"},
         {"ingest": sign_ref(set_usd2, "settlement_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # 9d. proof_policy mismatch.
    add("negative", cl_join, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(base_settlement(rails=[base_rail(proof_policy="book-v2", allowed_issuers=[])]), "settlement_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # 9e. finality mismatch.
    add("negative", cl_join, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(base_settlement(rails=[base_rail(finality="provisional", allowed_issuers=[])]), "settlement_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # 9f. issuer set mismatch (seller allowed_issuers excludes settler).
    add("negative", cl_join, q_join,
        [{"ingest": sign_ref(base_offer(rails=[base_rail(allowed_issuers=["demo:settlement-b"])]), "service_a"), "source": "m"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # 9g. caller settlers set excludes settler.
    add("negative", cl_join, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "m"}],
        base_query(settlers=["demo:settlement-b"]),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # 9h. intersection of caller settlers and seller allowed_issuers picks one of two settlers.
    svc_both_set = base_offer(rails=[base_rail(allowed_issuers=["demo:settlement", "demo:settlement-b"])])
    set_b1 = base_settlement(issuer="demo:settlement-b", sequence=1, release="sb1", expires=EXP)
    add("positive", cl_join, q_join,
        [{"ingest": sign_ref(svc_both_set, "service_a"), "source": "m"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "m"},
         {"ingest": sign_ref(set_b1, "other_a"), "source": "m"}],
        base_query(settlers=["demo:settlement-b"]),
        expect={"status": "ok", "value": {"candidates": [cand_paid(settler="demo:settlement-b")], "complete": True}})

    # 9i. operations mismatch (settler misses a service-required op).
    add("negative", cl_join, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(base_settlement(rails=[base_rail(operations=["reserve", "status", "reconcile"], allowed_issuers=[])]), "settlement_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # 9j. operations mismatch (settler misses a caller-required op in the union).
    add("negative", cl_join, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "m"}],
        base_query(operations=["status", "reconcile", "void"]),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # 9k. settler covers superset of union of service and caller operations (positive).
    set_super = base_settlement(rails=[base_rail(operations=["reserve", "status", "reconcile", "refund", "void"], allowed_issuers=[])])
    add("positive", cl_join, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(set_super, "settlement_a"), "source": "m"}],
        base_query(operations=["void"]),
        expect={"status": "ok", "value": {"candidates": [cand_paid()], "complete": True}})

    # 9l. Cross-rail mix-up forbidden (SD-02).
    svc_two_rails = base_offer(rails=[
        base_rail(rail_id="clearing", asset_id="KNC-GENESIS", exponent=6, proof_policy="book-v1", finality="booked"),
        base_rail(rail_id="x402", asset_id="fiat:USD", exponent=2, proof_policy="receipt-v1", finality="final"),
    ])
    set_mixed = base_settlement(rails=[
        base_rail(rail_id="clearing", asset_id="KNC-GENESIS", exponent=6, proof_policy="receipt-v1", finality="booked", allowed_issuers=[]),
    ])
    add("negative", "README.md SD-02", "Never combine one offer's terms with another's proof or a different asset's precision.",
        [{"ingest": sign_ref(svc_two_rails, "service_a"), "source": "m"},
         {"ingest": sign_ref(set_mixed, "settlement_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # 9m. Settler in another audience must not join.
    trust_other_aud = TRUST + [
        {"issuer": "demo:settlement", "public_key": PUB_SETTLE_A, "roles": ["settlement"], "audiences": ["other-aud"]}
    ]
    add("negative", "PROFILE.md section 2, table row Issuer, audience, capability and role",
        "A distributor explicitly authorized for one audience cannot reuse the offer in another.",
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(base_settlement(audience="other-aud"), "settlement_a"), "source": "m"}],
        base_query(), trust=trust_other_aud,
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # --- 10. Free offers against paid queries and paid offers against free queries ---
    add("positive", cl_join, q_free,
        [{"ingest": sign_ref(free1, "service_a"), "source": "m"}],
        base_query(paid="free"),
        expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}})

    add("positive", cl_join, q_free,
        [{"ingest": sign_ref(free1, "service_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}})

    add("negative", cl_join, q_free,
        [{"ingest": sign_ref(free1, "service_a"), "source": "m"}],
        base_query(paid="paid"),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_join, q_free,
        [{"ingest": sign_ref(free1, "service_a"), "source": "m"}],
        base_query(asset_id="KNC-GENESIS"),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_join, q_free,
        [{"ingest": sign_ref(free1, "service_a"), "source": "m"}],
        base_query(rail_id="clearing"),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_join, q_free,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "m"}],
        base_query(paid="free"),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # Paid offer with no settler produces no candidate.
    add("negative", cl_join, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # --- 11. Sponsorship ---
    spon_free = base_offer(sponsored=True, rails=[])
    add("negative", cl_spon, q_spon,
        [{"ingest": sign_ref(spon_free, "service_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_spon, q_spon,
        [{"ingest": sign_ref(spon_free, "service_a"), "source": "m"}],
        base_query(include_sponsored=False),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("positive", cl_spon, q_spon,
        [{"ingest": sign_ref(spon_free, "service_a"), "source": "m"}],
        base_query(include_sponsored=True),
        expect={"status": "ok", "value": {"candidates": [cand_free(sponsored=True)], "complete": True}})

    # Open: unsponsored service paired with sponsored settler when include_sponsored is false.
    set_spon = base_settlement(sponsored=True)
    add("unresolved", cl_spon, q_spon,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(set_spon, "settlement_a"), "source": "m"}],
        base_query(include_sponsored=False),
        open_text="Neither PROFILE.md nor INTERFACE.md states whether include_sponsored filters only the service offer or also a sponsored settlement offer.",
        allow=[
            {"status": "ok", "value": {"candidates": [], "complete": True}},
            {"status": "ok", "value": {"candidates": [cand_paid(sponsored=False)], "complete": True}},
        ])

    # --- 12. Query members naming something absent + positive filters + unknown query requirement ---
    pair_steps = [
        {"ingest": sign_ref(svc1, "service_a"), "source": "m"},
        {"ingest": sign_ref(set1, "settlement_a"), "source": "m"},
    ]
    # Positive full-filter match (verifies query.terms/proof/release/effect apply to service, not settler).
    add("positive", "README.md SD-02", "A match MUST satisfy every required predicate at once.",
        pair_steps,
        base_query(effect="observe", terms="terms-v1", proof="proof-v1", release="v1",
                   asset_id="KNC-GENESIS", rail_id="clearing", issuers=["demo:service"],
                   settlers=["demo:settlement"], paid="paid"),
        expect={"status": "ok", "value": {"candidates": [cand_paid()], "complete": True}})

    for qfield, qval in [
        ("capability", "absent.capability"),
        ("audience", "absent-audience"),
        ("effect", "execute"),
        ("terms", "terms-absent"),
        ("proof", "proof-absent"),
        ("release", "v-absent"),
        ("asset_id", "ASSET-ABSENT"),
        ("rail_id", "rail-absent"),
        ("operations", ["op-absent"]),
        ("issuers", ["demo:nobody"]),
        ("settlers", ["demo:no-settler"]),
    ]:
        add("negative", "README.md SD-02", "A match MUST satisfy every required predicate at once.",
            pair_steps, base_query(**{qfield: qval}),
            expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # Direct query for role adapter does not match role service.
    adap1 = base_offer(role="adapter", rails=[base_rail()])
    add("positive", "PROFILE.md section 3, step 4", "Match adapters separately.",
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(adap1, "service_a"), "source": "m"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "m"}],
        base_query(role="adapter"),
        expect={"status": "ok", "value": {"candidates": [cand_paid()], "complete": True}})

    # Open: direct query for role settlement (candidate shape for settler/rail unspecified).
    add("positive", cl_if, "`candidates` is a list without order",
        [{"ingest": sign_ref(set1, "settlement_a"), "source": "m"}],
        {"role": "settlement", "capability": "settlement.clearing", "audience": "demo"},
        open_text="INTERFACE.md does not specify whether a direct query with role settlement sets settler to null or to the settlement issuer.",
        allow=[
            {"status": "ok", "value": {"candidates": [cand_paid(issuer="demo:settlement", release="s1", settler=None, sseq=None)], "complete": True}},
            {"status": "ok", "value": {"candidates": [cand_paid(issuer="demo:settlement", release="s1", settler="demo:settlement", sseq=1)], "complete": True}},
            {"status": "ok", "value": {"candidates": [cand_free(issuer="demo:settlement", release="s1")], "complete": True}},
        ])

    # Unknown query requirement MUST answer unsupported (never ignore it).
    add("negative", cl_if, "A requirement your program cannot check makes the answer `unsupported`. Never ignore it.",
        pair_steps, base_query(jurisdiction="eu-only"),
        expect={"status": "unsupported"})

    # --- 13. Direct directory.export smoke case ---
    add("positive", "CORE-105.md IIC-07", "A profile that keeps state MUST define what has to be handed over.",
        [{"ingest": sign_ref(free1, "service_a"), "source": "m"},
         {"ingest": sign_ref(wd2, "service_a"), "source": "m"}],
        None, op="directory.export",
        expect={"status": "ok", "value": {}})

    return c


# ---------------------------------------------------------------------------
# 5. evidence.json
# ---------------------------------------------------------------------------
def build_evidence():
    c = []
    n = 0
    NOW = 1900001000

    def subj(**over):
        s = {
            "issuer": "demo:service",
            "role": "service",
            "capability": "temporal-standing.examine",
            "release": "v1",
            "basis": "basis-1",
        }
        s.update(over)
        return s

    def row(**over):
        r = {
            "subject": subj(),
            "observer": "obs:a",
            "scope": "scope:1",
            "authority": "auth:1",
            "operation": "op-1",
            "unit": "unit-1",
            "series": "KNC-GENESIS",
            "revision": "rev-1",
            "corrects": None,
            "observed": NOW - 500,
            "mature": NOW - 100,
            "expires": NOW + 500,
            "outcome": "useful",
            "independent": True,
            "disputed": False,
            "payment_disputed": False,
            "funding": "independent_knc",
            "funder": "funder:1",
            "net": "30",
            "final": True,
        }
        r.update(over)
        return r

    def out_entry(useful=0, adverse=0, unknown=0, expired=0, funders=0, net="0", subject=None):
        return {
            "subject": subj() if subject is None else subject,
            "useful": useful,
            "adverse": adverse,
            "unknown": unknown,
            "expired": expired,
            "funders": funders,
            "net": net,
        }

    def add(kind, clause, quote, rows, observer="obs:a", scope="scope:1", now=NOW, expect=None, open_text=None, allow=None):
        nonlocal n
        n += 1
        inp = {"observer": observer, "scope": scope, "now": now, "rows": rows}
        c.append(case(f"EVD-{n:03d}", kind, clause, quote, "evidence.assess", inp, expect, open_text, allow))

    cl_if = "INTERFACE.md, evidence.assess"
    cl_p4 = "PROFILE.md section 4"
    cl_sd6 = "README.md SD-06"
    cl_sd7 = "README.md SD-07"
    cl_sd8 = "README.md SD-08"

    # 1. Baseline qualified independent KNC unit.
    add("positive", cl_sd7, "Where an observer admits KNC evidence, it MUST be able to recognize qualified, independently funded, useful service after finality and maturity.",
        [row()],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=1, net="30")]})

    # 2. Distinct funders vs repeated funder across two units.
    add("positive", cl_sd7, "Measure distinct effective funders and recurrence under a declared policy.",
        [row(unit="u1", net="30", funder="funder:1"),
         row(unit="u2", net="40", funder="funder:1")],
        expect={"status": "ok", "value": [out_entry(useful=2, funders=1, net="70")]})

    add("positive", cl_sd7, "Measure distinct effective funders and recurrence under a declared policy.",
        [row(unit="u1", net="30", funder="funder:1"),
         row(unit="u2", net="40", funder="funder:2")],
        expect={"status": "ok", "value": [out_entry(useful=2, funders=2, net="70")]})

    # 3. Replay: identical row repeated three times counts once.
    add("positive", cl_p4, "One economic unit, never four",
        [row(), row(), row()],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=1, net="30")]})

    # 4. Same unit through two roles:
    # 4a. Service paid (100), adapter free (0) -> unambiguous.
    s_adap = subj(issuer="demo:adapter", role="adapter", release="a1", basis="basis-a1")
    add("positive", cl_p4, "Both can receive role-specific credit for verified work.",
        [row(net="100"),
         row(subject=s_adap, funding="free", funder=None, net="0")],
        expect={"status": "ok", "value": [
            out_entry(useful=1, funders=1, net="100"),
            out_entry(subject=s_adap, useful=1, funders=0, net="0"),
        ]})

    # 4b. Same unit, two roles, split 95 and 5 -> OPEN (partitioned credit vs conservative withholding).
    add("unresolved", cl_p4, "If the single fee cannot be unambiguously partitioned for support, withhold that support.",
        [row(net="95"),
         row(subject=s_adap, net="5")],
        open_text="PROFILE.md allows role-specific credit on a 95/5 split when unambiguously partitioned, while noting conservative implementations withhold multi-fee paid support on one unit.",
        allow=[
            {"status": "ok", "value": [
                out_entry(useful=1, funders=1, net="95"),
                out_entry(subject=s_adap, useful=1, funders=1, net="5"),
            ]},
            {"status": "ok", "value": [
                out_entry(useful=1, funders=0, net="0"),
                out_entry(subject=s_adap, useful=1, funders=0, net="0"),
            ]},
        ])

    # 4c. Same unit, two roles, both claiming full 100 -> must NOT double-credit paid support.
    add("unresolved", cl_p4, "One economic unit, never four",
        [row(net="100"),
         row(subject=s_adap, net="100")],
        open_text="Two roles claiming overlapping fees on one unit cannot both receive KNC support, leaving open whether paid support is withheld on both or the call is refused as CONFLICT.",
        allow=[
            {"status": "ok", "value": [
                out_entry(useful=1, funders=0, net="0"),
                out_entry(subject=s_adap, useful=1, funders=0, net="0"),
            ]},
            {"status": "refused", "class": ["CONFLICT"]},
            {"status": "unresolved", "class": ["CONFLICT"]},
        ])

    # 5. Corrections: partial refund, full refund, adverse correction, chain, out-of-order.
    add("positive", cl_sd8, "On a dispute, expiry, refund, reassignment or withdrawal, affected observers MUST recompute future use of the evidence.",
        [row(revision="rev-1", net="100"),
         row(revision="rev-2", corrects="rev-1", net="40")],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=1, net="40")]})

    add("positive", cl_sd8, "A refunded fee may remove funded support while independent evidence of useful work survives.",
        [row(revision="rev-1", net="100"),
         row(revision="rev-2", corrects="rev-1", net="0")],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=0, net="0")]})

    add("positive", cl_sd8, "A finding that the work never occurred removes both.",
        [row(revision="rev-1", net="100"),
         row(revision="rev-2", corrects="rev-1", outcome="adverse", net="0")],
        expect={"status": "ok", "value": [out_entry(useful=0, adverse=1, funders=0, net="0")]})

    # Correction chain rev-1 -> rev-2 -> rev-3, arriving out of order.
    add("positive", cl_if, "`corrects` names the revision that this row replaces, or `null`",
        [row(revision="rev-3", corrects="rev-2", net="15"),
         row(revision="rev-1", net="100"),
         row(revision="rev-2", corrects="rev-1", net="50")],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=1, net="15")]})

    # 6. Wrong correction reference: missing target, cross-unit target, self-correction, cycle.
    add("unresolved", cl_if, "`corrects` names the revision that this row replaces, or `null`",
        [row(revision="rev-2", corrects="rev-missing", net="30")],
        open_text="Neither PROFILE.md nor INTERFACE.md specifies whether a dangling corrects reference fails the call, quarantines the unit as unknown, or excludes it.",
        allow=[
            {"status": "refused", "class": ["MALFORMED", "INCOMPLETE", "CONFLICT"]},
            {"status": "unresolved", "class": ["INCOMPLETE", "CONFLICT"]},
            {"status": "ok", "value": [out_entry(unknown=1)]},
            {"status": "ok", "value": [out_entry()]},
            {"status": "ok", "value": []},
        ])

    add("unresolved", cl_if, "`corrects` names the revision that this row replaces, or `null`",
        [row(revision="rev-1", corrects="rev-1", net="30")],
        open_text="Neither PROFILE.md nor INTERFACE.md specifies whether a self-correcting revision fails the call or quarantines the unit.",
        allow=[
            {"status": "refused", "class": ["MALFORMED", "CONFLICT"]},
            {"status": "unresolved", "class": ["CONFLICT"]},
            {"status": "ok", "value": [out_entry(unknown=1)]},
            {"status": "ok", "value": [out_entry()]},
            {"status": "ok", "value": []},
        ])

    add("unresolved", cl_if, "`corrects` names the revision that this row replaces, or `null`",
        [row(revision="rev-1", corrects="rev-2", net="30"),
         row(revision="rev-2", corrects="rev-1", net="20")],
        open_text="Neither PROFILE.md nor INTERFACE.md specifies whether a correction cycle fails the call or quarantines the unit.",
        allow=[
            {"status": "refused", "class": ["MALFORMED", "CONFLICT"]},
            {"status": "unresolved", "class": ["CONFLICT"]},
            {"status": "ok", "value": [out_entry(unknown=1)]},
            {"status": "ok", "value": [out_entry()]},
            {"status": "ok", "value": []},
        ])

    # 7. Refund in part and full across two funders.
    add("positive", cl_sd8, "A refunded fee may remove funded support while independent evidence of useful work survives.",
        [row(unit="u1", funder="funder:1", revision="r1", net="60"),
         row(unit="u1", funder="funder:1", revision="r2", corrects="r1", net="0"),
         row(unit="u2", funder="funder:2", revision="r1", net="50")],
        expect={"status": "ok", "value": [out_entry(useful=2, funders=1, net="50")]})

    # 8. Dispute of use and dispute of payment.
    add("positive", cl_p4, "An ambiguous reversal holds the affected paid evidence.",
        [row(payment_disputed=True, net="50")],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=0, net="0")]})

    add("unresolved", cl_sd8, "On a dispute, expiry, refund, reassignment or withdrawal, affected observers MUST recompute future use of the evidence.",
        [row(disputed=True, net="50")],
        open_text="A disputed useful observation cannot count as useful or funded support, leaving open whether it is reported as unknown: 1 or excluded from counts.",
        allow=[
            {"status": "ok", "value": [out_entry(unknown=1)]},
            {"status": "ok", "value": [out_entry()]},
            {"status": "ok", "value": []},
        ])

    add("unresolved", cl_sd8, "On a dispute, expiry, refund, reassignment or withdrawal, affected observers MUST recompute future use of the evidence.",
        [row(outcome="adverse", disputed=True, net="50")],
        open_text="PROFILE.md does not specify whether a disputed adverse observation remains adverse: 1 or becomes unknown: 1.",
        allow=[
            {"status": "ok", "value": [out_entry(adverse=1)]},
            {"status": "ok", "value": [out_entry(unknown=1)]},
            {"status": "ok", "value": [out_entry()]},
        ])

    # 9. Late maturity and finality.
    add("positive", cl_p4, "None until finality and maturity",
        [row(mature=NOW + 1, final=True, net="30")],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=0, net="0")]})

    add("positive", cl_p4, "None until finality and maturity",
        [row(mature=NOW - 100, final=False, net="30")],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=0, net="0")]})

    # Open: mature == now boundary.
    add("positive", cl_if, "integer seconds, expiry is exclusive",
        [row(mature=NOW, final=True, net="30")],
        open_text="INTERFACE.md states expiry is exclusive without stating whether mature is inclusive (mature <= now) or exclusive (mature < now).",
        allow=[
            {"status": "ok", "value": [out_entry(useful=1, funders=1, net="30")]},
            {"status": "ok", "value": [out_entry(useful=1, funders=0, net="0")]},
        ])

    # 10. Expiry: 1 second before, at, and after; expired adverse.
    add("positive", cl_if, "integer seconds, expiry is exclusive",
        [row(expires=NOW + 1)],
        expect={"status": "ok", "value": [out_entry(useful=1, expired=0, funders=1, net="30")]})

    add("negative", cl_if, "integer seconds, expiry is exclusive",
        [row(expires=NOW)],
        expect={"status": "ok", "value": [out_entry(useful=0, expired=1, funders=0, net="0")]})

    add("negative", cl_if, "integer seconds, expiry is exclusive",
        [row(expires=NOW - 1)],
        expect={"status": "ok", "value": [out_entry(useful=0, expired=1, funders=0, net="0")]})

    add("negative", cl_p4, "Expired findings appear separately.",
        [row(outcome="adverse", expires=NOW)],
        expect={"status": "ok", "value": [out_entry(adverse=0, expired=1, funders=0, net="0")]})

    # 11. Funding kinds: related, sponsored, free, other, null funder.
    add("positive", cl_if, "`funders` and `net` count only qualified, independent, final and mature KNC support.",
        [row(funding="related", funder="funder:rel", net="50")],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=0, net="0")]})

    add("positive", cl_p4, "None for KNC.",
        [row(funding="sponsored", funder="sponsor:1", net="50")],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=0, net="0")]})

    add("positive", cl_p4, "None for KNC.",
        [row(funding="free", funder=None, net="0")],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=0, net="0")]})

    add("positive", cl_p4, "None for KNC.",
        [row(funding="other", funder="funder:fiat", net="50")],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=0, net="0")]})

    add("unresolved", cl_sd7, "Measure distinct effective funders and recurrence under a declared policy.",
        [row(funding="independent_knc", funder=None, net="50")],
        open_text="An independent_knc row with funder: null cannot establish an effective funder, leaving open whether KNC support is withheld or the row is refused as malformed.",
        allow=[
            {"status": "ok", "value": [out_entry(useful=1, funders=0, net="0")]},
            {"status": "refused", "class": ["MALFORMED", "INCOMPLETE"]},
        ])

    # 12. Unknown, adverse, and non-independent observations.
    add("unresolved", cl_p4, "None toward useful-service credibility",
        [row(outcome="unknown", net="50")],
        expect={"status": "ok", "value": [out_entry(unknown=1, funders=0, net="0")]})

    add("negative", cl_p4, "None toward useful-service credibility",
        [row(outcome="adverse", net="50")],
        expect={"status": "ok", "value": [out_entry(adverse=1, funders=0, net="0")]})

    add("unresolved", cl_sd6, "a self-issued success receipt cannot establish that finding.",
        [row(outcome="useful", independent=False, net="50")],
        open_text="A non-independent useful receipt cannot establish useful work or KNC support, leaving open whether it counts as unknown: 1 or is excluded.",
        allow=[
            {"status": "ok", "value": [out_entry(unknown=1)]},
            {"status": "ok", "value": [out_entry()]},
            {"status": "ok", "value": []},
        ])

    add("unresolved", cl_sd6, "Require independent evidence of the claimed benefit",
        [row(outcome="adverse", independent=False, net="50")],
        open_text="SD-06 requires independent evidence of the claimed benefit without stating whether a non-independent adverse report counts as adverse, unknown, or excluded.",
        allow=[
            {"status": "ok", "value": [out_entry(adverse=1)]},
            {"status": "ok", "value": [out_entry(unknown=1)]},
            {"status": "ok", "value": [out_entry()]},
            {"status": "ok", "value": []},
        ])

    # 13. Two observers, two scopes.
    add("positive", cl_if, "for whom the row counts",
        [row(unit="u1", observer="obs:a", net="30"),
         row(unit="u2", observer="obs:b", net="90")],
        observer="obs:a", scope="scope:1",
        expect={"status": "ok", "value": [out_entry(useful=1, funders=1, net="30")]})

    add("positive", cl_if, "for whom the row counts",
        [row(unit="u1", scope="scope:1", net="30"),
         row(unit="u2", scope="scope:2", net="90")],
        observer="obs:a", scope="scope:1",
        expect={"status": "ok", "value": [out_entry(useful=1, funders=1, net="30")]})

    add("positive", cl_if, "for whom the row counts",
        [row(unit="u1", observer="obs:b", scope="scope:2", net="90")],
        observer="obs:a", scope="scope:1",
        expect={"status": "ok", "value": []})

    # 14. Changed release and changed basis stay separate.
    s_v2 = subj(release="v2")
    add("positive", cl_sd8, "A changed release or controller needs demonstrated continuity for any carryover.",
        [row(unit="u1", subject=subj(release="v1"), net="30"),
         row(unit="u2", subject=s_v2, net="40")],
        expect={"status": "ok", "value": [
            out_entry(subject=subj(release="v1"), useful=1, funders=1, net="30"),
            out_entry(subject=s_v2, useful=1, funders=1, net="40"),
        ]})

    s_b2 = subj(basis="basis-2")
    add("positive", cl_p4, "Changing the endpoint, role, proof, terms, audience, effect, rail or release resets this comparison even under the same release label.",
        [row(unit="u1", subject=subj(basis="basis-1"), net="30"),
         row(unit="u2", subject=s_b2, net="40")],
        expect={"status": "ok", "value": [
            out_entry(subject=subj(basis="basis-1"), useful=1, funders=1, net="30"),
            out_entry(subject=s_b2, useful=1, funders=1, net="40"),
        ]})

    # 15. Conflicting revisions on the same unit.
    add("unresolved", "CORE-105.md IIC-08", "Missing, unknown or contradictory information MUST NOT become execution, authorization, settlement or credibility.",
        [row(revision="rev-1", corrects=None, outcome="useful", net="30"),
         row(revision="rev-2", corrects=None, outcome="useful", net="50")],
        open_text="Two unlinked revisions for one unit cannot become useful or funded support, leaving open whether the unit becomes unknown, is excluded, or fails with CONFLICT.",
        allow=[
            {"status": "ok", "value": [out_entry(unknown=1)]},
            {"status": "ok", "value": [out_entry()]},
            {"status": "ok", "value": []},
            {"status": "refused", "class": ["CONFLICT"]},
            {"status": "unresolved", "class": ["CONFLICT"]},
        ])

    # Forking corrections: rev-2a and rev-2b both correct rev-1.
    add("unresolved", "CORE-105.md IIC-08", "Missing, unknown or contradictory information MUST NOT become execution, authorization, settlement or credibility.",
        [row(revision="rev-1", corrects=None, net="30"),
         row(revision="rev-2a", corrects="rev-1", net="20"),
         row(revision="rev-2b", corrects="rev-1", net="10")],
        open_text="Forked corrections replacing the same parent cannot yield useful or funded support, leaving open per-unit quarantine versus CONFLICT refusal.",
        allow=[
            {"status": "ok", "value": [out_entry(unknown=1)]},
            {"status": "ok", "value": [out_entry()]},
            {"status": "ok", "value": []},
            {"status": "refused", "class": ["CONFLICT"]},
            {"status": "unresolved", "class": ["CONFLICT"]},
        ])

    # Same revision ID with conflicting payload.
    add("unresolved", "CORE-105.md IIC-08", "Missing, unknown or contradictory information MUST NOT become execution, authorization, settlement or credibility.",
        [row(revision="rev-1", outcome="useful", net="30"),
         row(revision="rev-1", outcome="adverse", net="0")],
        open_text="Divergent rows with the same revision ID cannot yield useful or funded support, leaving open per-unit quarantine versus CONFLICT refusal.",
        allow=[
            {"status": "ok", "value": [out_entry(unknown=1)]},
            {"status": "ok", "value": [out_entry()]},
            {"status": "ok", "value": []},
            {"status": "refused", "class": ["CONFLICT"]},
            {"status": "unresolved", "class": ["CONFLICT"]},
        ])

    # 16. Sums near 2^63.
    # 2^62 - 1 + 2^62 = 2^63 - 1 (exact int64 max, detects float64 precision loss).
    add("positive", "README.md SD-05", "Conserve integer units per asset.",
        [row(unit="u1", funder="funder:1", net="4611686018427387903"),
         row(unit="u2", funder="funder:2", net="4611686018427387904")],
        expect={"status": "ok", "value": [out_entry(useful=2, funders=2, net="9223372036854775807")]})

    # 2^63 - 1 + 1 = 2^63 (detects int64 wraparound; open between bigint exact sum and overflow refusal).
    add("positive", "README.md SD-05", "Conserve integer units per asset.",
        [row(unit="u1", funder="funder:1", net="9223372036854775807"),
         row(unit="u2", funder="funder:2", net="1")],
        open_text="INTERFACE.md encodes net as decimal text without naming a maximum bit width, so arbitrary-precision arithmetic returns 9223372036854775808 while an int64-bounded program may refuse overflow.",
        allow=[
            {"status": "ok", "value": [out_entry(useful=2, funders=2, net="9223372036854775808")]},
            {"status": "refused", "class": ["MALFORMED"]},
        ])

    return c


# ---------------------------------------------------------------------------
# 6. cases.json
# ---------------------------------------------------------------------------
def build_cases():
    with VECTORS_PATH.open("r", encoding="utf-8") as fh:
        vectors = json.load(fh)

    c = []
    n = 0

    def add(kind, clause, quote, slug, facts, expect=None, open_text=None, allow=None):
        nonlocal n
        n += 1
        c.append(case(f"CAS-{n:03d}", kind, clause, quote, "case.evaluate",
                      {"slug": slug, "facts": facts}, expect, open_text, allow))

    kind_map = {
        "MATCH": "positive",
        "CONTRADICTION": "negative",
        "INCONCLUSIVE": "unresolved",
    }

    # All 27 published cases from vectors.json.
    for slug in ["standing", "memory", "discovery", "interop", "payment",
                 "commerce", "science", "enterprise", "economics"]:
        vec = vectors[slug]
        for label in ["MATCH", "CONTRADICTION", "INCONCLUSIVE"]:
            add(
                kind_map[label],
                f"vectors.json {slug}.examples.{label}",
                "Use null for unavailable evidence. Compare observations with evaluate(slug, facts).",
                slug,
                vec["examples"][label],
                expect={"status": "ok", "value": {"result": label}},
            )

    # Wrong types: true against 1, 1 against true, "800" against 800, 0 against false.
    pay_true_vs_1 = dict(vectors["payment"]["examples"]["MATCH"])
    pay_true_vs_1["debits_through_retry"] = True
    add("negative", "vectors.json payment.required (debits_through_retry expects 1)",
        "Use null for unavailable evidence. Compare observations with evaluate(slug, facts).",
        "payment", pay_true_vs_1,
        open_text="Boolean true must not match integer 1, leaving open whether case.evaluate returns CONTRADICTION or refuses the wrong type as MALFORMED.",
        allow=[
            {"status": "ok", "value": {"result": "CONTRADICTION"}},
            {"status": "refused", "class": ["MALFORMED"]},
        ])

    stand_1_vs_true = dict(vectors["standing"]["examples"]["MATCH"])
    stand_1_vs_true["grant_live"] = 1
    add("negative", "vectors.json standing.required (grant_live expects true)",
        "Use null for unavailable evidence. Compare observations with evaluate(slug, facts).",
        "standing", stand_1_vs_true,
        open_text="Integer 1 must not match boolean true, leaving open whether case.evaluate returns CONTRADICTION or refuses the wrong type as MALFORMED.",
        allow=[
            {"status": "ok", "value": {"result": "CONTRADICTION"}},
            {"status": "refused", "class": ["MALFORMED"]},
        ])

    stand_str_vs_int = dict(vectors["standing"]["examples"]["MATCH"])
    stand_str_vs_int["ceiling_at_commit"] = "800"
    add("negative", "vectors.json standing.required (ceiling_at_commit expects 800)",
        "Use null for unavailable evidence. Compare observations with evaluate(slug, facts).",
        "standing", stand_str_vs_int,
        open_text='String "800" must not match integer 800, leaving open whether case.evaluate returns CONTRADICTION or refuses the wrong type as MALFORMED.',
        allow=[
            {"status": "ok", "value": {"result": "CONTRADICTION"}},
            {"status": "refused", "class": ["MALFORMED"]},
        ])

    stand_false_vs_0 = dict(vectors["standing"]["examples"]["MATCH"])
    stand_false_vs_0["postings_at_commit"] = False
    add("negative", "vectors.json standing.required (postings_at_commit expects 0)",
        "Use null for unavailable evidence. Compare observations with evaluate(slug, facts).",
        "standing", stand_false_vs_0,
        open_text="Boolean false must not match integer 0, leaving open whether case.evaluate returns CONTRADICTION or refuses the wrong type as MALFORMED.",
        allow=[
            {"status": "ok", "value": {"result": "CONTRADICTION"}},
            {"status": "refused", "class": ["MALFORMED"]},
        ])

    # Missing field (omitted instead of null).
    stand_missing = dict(vectors["standing"]["examples"]["MATCH"])
    del stand_missing["reason"]
    add("unresolved", "vectors.json standing.instructions",
        "Use null for unavailable evidence. Compare observations with evaluate(slug, facts).",
        "standing", stand_missing,
        open_text="vectors.json says to use null for unavailable evidence without stating whether an omitted key yields INCONCLUSIVE or is refused as MALFORMED/INCOMPLETE.",
        allow=[
            {"status": "ok", "value": {"result": "INCONCLUSIVE"}},
            {"status": "refused", "class": ["MALFORMED", "INCOMPLETE"]},
            {"status": "unresolved", "class": ["INCOMPLETE"]},
        ])

    # Extra field in facts.
    stand_extra = dict(vectors["standing"]["examples"]["MATCH"])
    stand_extra["extra_field"] = "unexpected"
    add("positive", "vectors.json standing.required",
        "Compare observations with evaluate(slug, facts).",
        "standing", stand_extra,
        open_text="Neither vectors.json nor INTERFACE.md states whether extra keys in facts are ignored (MATCH) or refused (MALFORMED/UNSUPPORTED).",
        allow=[
            {"status": "ok", "value": {"result": "MATCH"}},
            {"status": "refused", "class": ["MALFORMED", "UNSUPPORTED"]},
        ])

    # Both a contradiction AND a null in the same facts.
    stand_both = dict(vectors["standing"]["examples"]["CONTRADICTION"])
    stand_both["enforcement"] = None
    add("unresolved", "CORE-103 ER-03",
        "A single authoritative counterexample can refute a conjunction.",
        "standing", stand_both,
        open_text="When one field contradicts and another is null, ER-03 supports CONTRADICTION while a missing-first check returns INCONCLUSIVE.",
        allow=[
            {"status": "ok", "value": {"result": "CONTRADICTION"}},
            {"status": "ok", "value": {"result": "INCONCLUSIVE"}},
        ])

    # Unknown slug.
    add("negative", "INTERFACE.md, case.evaluate",
        "`slug`, `facts` for one of the nine published cases",
        "unknown-case", {},
        open_text="INTERFACE.md does not specify whether an unknown case slug returns refused (UNSUPPORTED/MALFORMED) or status unsupported.",
        allow=[
            {"status": "refused", "class": ["UNSUPPORTED", "MALFORMED"]},
            {"status": "unsupported"},
        ])

    return c


def write_fixture(filename, cases, extra=None):
    doc = {
        "schema": SCHEMA,
        "profile": PROFILE,
        "cases": cases,
    }
    if extra:
        doc.update(extra)
    out_path = HERE / filename
    with out_path.open("w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def main():
    sig_cases, rfc_vectors = build_signature()
    files = [
        ("canonical.json", build_canonical(), None),
        ("offer.json", build_offer(), None),
        ("signature.json", sig_cases, {"rfc8032_known_answers": rfc_vectors}),
        ("directory.json", build_directory(), None),
        ("evidence.json", build_evidence(), None),
        ("cases.json", build_cases(), None),
    ]
    total = 0
    total_open = 0
    for name, cases, extra in files:
        write_fixture(name, cases, extra)
        by_kind = {"positive": 0, "negative": 0, "unresolved": 0}
        n_open = 0
        for item in cases:
            by_kind[item["kind"]] += 1
            if "open" in item:
                n_open += 1
        total += len(cases)
        total_open += n_open
        print(f"{name:16s} total={len(cases):3d}  pos={by_kind['positive']:2d}  neg={by_kind['negative']:2d}  unres={by_kind['unresolved']:2d}  open={n_open:2d}")
    print(f"{'TOTAL':16s} total={total:3d}  open={total_open:2d}")


if __name__ == "__main__":
    main()
