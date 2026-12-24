#!/usr/bin/env python3
"""Generate WWAP-SERVICE/0.1 fixture files from hand-written case definitions.

Every expected outcome is written explicitly in this script from the corrected
specification text alone. No external program is imported. Every case quote is
checked verbatim against the cited specification or interface file.

Valid WWAP-SERVICE/0.1 signed records use {"$sign": ...} so the runner signs
them with each examined implementation. The few records that a strict 0.1
signer would refuse to sign (unsupported transport, WWAP-SERVICE/0.2 successor,
oversized signed record) are signed with textbook RFC 8032 Ed25519 using Python
standard library arithmetic, self-checked against all four RFC 8032 test
vectors in KEYS.json.
"""

import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUITE_DIR = HERE.parent
ROOT = SUITE_DIR.parents[1]
SPEC_SD = ROOT / "docs" / "proposals" / "service-discovery"
VECTORS_PATH = SPEC_SD / "vectors.json"
KEYS_PATH = HERE / "KEYS.json"

SCHEMA = "WWAA-IMPL-FIXTURES/0.1"
PROFILE = "WWAP-SERVICE/0.1"

SOURCE_DOCS = {
    "PROFILE.md": SPEC_SD / "PROFILE.md",
    "README.md": SPEC_SD / "README.md",
    "CONFORMANCE.md": SPEC_SD / "CONFORMANCE.md",
    "vectors.json": SPEC_SD / "vectors.json",
    "INTERFACE.md": SUITE_DIR / "INTERFACE.md",
    "CORE-105.md": ROOT / "docs" / "proposals" / "independent-implementation" / "README.md",
    "CORE-103": ROOT / "docs" / "proposals" / "evidence-reliance" / "README.md",
    "wwaa-master-specification-v5.6.2.md": ROOT / "docs" / "v5.6.2" / "wwaa-master-specification-v5.6.2.md",
}

with KEYS_PATH.open("r", encoding="utf-8") as fh:
    KEYS = json.load(fh)["keys"]

PUB_SERVICE_A = KEYS["service_a"]["public_key"]
PUB_SETTLE_A = KEYS["settlement_a"]["public_key"]
PUB_SERVICE_B = KEYS["service_b"]["public_key"]
PUB_OTHER_A = KEYS["other_a"]["public_key"]


# ---------------------------------------------------------------------------
# Pure-stdlib RFC 8032 Ed25519 (self-checked against KEYS.json on every run)
# ---------------------------------------------------------------------------
_ED_P = 2**255 - 19
_ED_L = 2**252 + 27742317777372353535851937790883648493
_ED_D = (-121665 * pow(121666, _ED_P - 2, _ED_P)) % _ED_P
_ED_BY = (4 * pow(5, _ED_P - 2, _ED_P)) % _ED_P
_ED_BX = 15112221349535400772501151409588531511454012693041857206046113283949847762202
_ED_B = (_ED_BX, _ED_BY, 1, (_ED_BX * _ED_BY) % _ED_P)


def _ed_add(p1, p2):
    x1, y1, z1, t1 = p1
    x2, y2, z2, t2 = p2
    a = ((y1 - x1) * (y2 - x2)) % _ED_P
    b = ((y1 + x1) * (y2 + x2)) % _ED_P
    c = (2 * _ED_D * t1 * t2) % _ED_P
    d = (2 * z1 * z2) % _ED_P
    e = (b - a) % _ED_P
    f = (d - c) % _ED_P
    g = (d + c) % _ED_P
    h = (b + a) % _ED_P
    return ((e * f) % _ED_P, (g * h) % _ED_P, (f * g) % _ED_P, (e * h) % _ED_P)


def _ed_mul(s, pt):
    q = (0, 1, 1, 0)
    r = pt
    while s > 0:
        if s & 1:
            q = _ed_add(q, r)
        r = _ed_add(r, r)
        s >>= 1
    return q


def _ed_encode(pt):
    x, y, z, _ = pt
    zi = pow(z, _ED_P - 2, _ED_P)
    x = (x * zi) % _ED_P
    y = (y * zi) % _ED_P
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


def ed25519_sign(seed_hex, msg_bytes):
    seed_bytes = bytes.fromhex(seed_hex)
    h = hashlib.sha512(seed_bytes).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    pub = _ed_encode(_ed_mul(a, _ED_B))
    r = int.from_bytes(hashlib.sha512(h[32:] + msg_bytes).digest(), "little") % _ED_L
    rp = _ed_encode(_ed_mul(r, _ED_B))
    k = int.from_bytes(hashlib.sha512(rp + pub + msg_bytes).digest(), "little") % _ED_L
    s = (r + k * a) % _ED_L
    return pub.hex(), (rp + s.to_bytes(32, "little")).hex()


def verify_rfc8032_keys():
    for name, entry in KEYS.items():
        pub, sig = ed25519_sign(entry["seed"], bytes.fromhex(entry["message"]))
        assert pub == entry["public_key"], f"RFC 8032 public key mismatch for {name}"
        assert sig == entry["signature"], f"RFC 8032 signature mismatch for {name}"


# ---------------------------------------------------------------------------
# RFC 8785 JCS helper (non-negative integers, strings, arrays, objects)
# ---------------------------------------------------------------------------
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


def signing_input_bytes(body):
    return (body["profile"] + "\x00").encode("ascii") + jcs_serialize(body).encode("utf-8")


def signing_input_hex(body):
    return signing_input_bytes(body).hex()


KEY_MEMBERS = ("issuer", "role", "capability", "audience", "sequence")


def nine_keys():
    """More key pairs than a reader has to keep signatures for one body. For this examination only."""
    seeds = [hashlib.sha256(f"WWAA examination key {n}".encode()).hexdigest() for n in range(9)]
    return [(seed, ed25519_sign(seed, b"")[0]) for seed in seeds]


def presign_record(body, key="service_a"):
    """Pre-sign a record using RFC 8032 Ed25519 (for records a strict 0.1 offer.sign refuses)."""
    _, sig = ed25519_sign(KEYS[key]["seed"], signing_input_bytes(body))
    rec = dict(body)
    rec["signature"] = sig
    return jcs_serialize(rec)


def jcs_careless(val):
    """RFC 8785 key order while allowing floats and out-of-range integers (for XD-042)."""
    if val is None:
        return "null"
    if val is True:
        return "true"
    if val is False:
        return "false"
    if isinstance(val, int):
        return str(val)
    if isinstance(val, float):
        return json.dumps(val)
    if isinstance(val, str):
        return jcs_str(val)
    if isinstance(val, list):
        return "[" + ",".join(jcs_careless(x) for x in val) + "]"
    if isinstance(val, dict):
        items = sorted(val.items(), key=lambda kv: kv[0].encode("utf-16-be"))
        return "{" + ",".join(jcs_str(k) + ":" + jcs_careless(v) for k, v in items) + "}"
    raise TypeError("Unsupported type for careless JCS helper: %r" % (type(val),))


def presign_careless(body, key="service_a", raw_replace=None):
    """Pre-sign over the text a careless program would sign, optionally substituting raw text."""
    sig_in = (body["profile"] + "\x00").encode("ascii") + jcs_careless(body).encode("utf-8")
    _, sig = ed25519_sign(KEYS[key]["seed"], sig_in)
    rec = dict(body)
    rec["signature"] = sig
    out = jcs_careless(rec)
    if raw_replace is not None:
        old, new = raw_replace
        assert old in out, f"raw_replace target not found: {old!r}"
        out = out.replace(old, new, 1)
    return out


def pad_ref(text, target_bytes):
    return {"$pad": {"text": text if isinstance(text, str) else raw_json(text), "bytes": target_bytes}}


def nest_arrays(depth, empty=False):
    inner = "" if empty else "1"
    return "[" * depth + inner + "]" * depth


def nest_objects(depth, empty=False):
    inner = "{}" if empty else '{"a":1}'
    return '{"a":' * (depth - 1) + inner + "}" * (depth - 1)


def nest_mixed(depth, empty=False):
    parts, closers = [], []
    for level in range(depth - 1):
        if level % 2 == 0:
            parts.append('{"a":')
            closers.append("}")
        else:
            parts.append("[")
            closers.append("]")
    if (depth - 1) % 2 == 0:
        inner = "{}" if empty else '{"a":1}'
    else:
        inner = "[]" if empty else "[1]"
    return "".join(parts) + inner + "".join(reversed(closers))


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


def make_sized_offer(target_bytes):
    """Build a valid unsigned offer whose canonical JCS size is exactly target_bytes."""
    def padded_id(prefix, length):
        assert 1 <= length <= 256
        assert len(prefix) <= length
        return prefix + ("a" * (length - len(prefix)))

    rails = []
    # 7 full rails (~16 KB each = ~117 KB), then an 8th rail sized to hit target_bytes exactly.
    for r in range(7):
        ops = ["status", "reconcile"] + [padded_id(f"op-{r}-{i}-", 256) for i in range(30)]
        iss = [padded_id(f"demo:settle-{r}-{i}-", 256) for i in range(32)]
        rails.append(base_rail(
            rail_id=padded_id(f"rail-{r}-", 256),
            asset_id="KNC-GENESIS",
            exponent=6,
            proof_policy=padded_id(f"pp-{r}-", 256),
            finality=padded_id(f"fin-{r}-", 256),
            operations=ops,
            allowed_issuers=iss,
        ))

    # Build 8th rail incrementally until within 250 bytes of target_bytes.
    r8_ops = ["status", "reconcile"]
    r8_iss = ["demo:settle-8-0"]
    r8 = base_rail(rail_id="rail-7", operations=r8_ops, allowed_issuers=r8_iss)
    offer = base_offer(rails=rails + [r8])

    idx = 0
    while len(jcs_serialize(offer).encode("utf-8")) + 259 < target_bytes:
        if len(r8_ops) < 32:
            r8_ops.append(padded_id(f"op-7-{idx}-", 256))
        elif len(r8_iss) < 32:
            r8_iss.append(padded_id(f"demo:settle-7-{idx}-", 256))
        else:
            raise ValueError("Cannot reach target_bytes with 8 rails")
        idx += 1

    # Add one last identifier sized to hit target_bytes exactly.
    cur = len(jcs_serialize(offer).encode("utf-8"))
    # Adding a string element adds 3 bytes of JSON framing: ,""
    need = target_bytes - cur - 3
    if need < 10:
        # Shrink the previous entry slightly so the final entry has room.
        if len(r8_iss) > 1:
            r8_iss[-1] = padded_id("demo:settle-7-adj-", 100)
        else:
            r8_ops[-1] = padded_id("op-7-adj-", 100)
        cur = len(jcs_serialize(offer).encode("utf-8"))
        need = target_bytes - cur - 3
    assert 10 <= need <= 256, f"Unexpected padding size {need}"
    if len(r8_iss) < 32:
        r8_iss.append(padded_id("demo:pad-", need))
    else:
        r8_ops.append(padded_id("op-pad-", need))

    actual = len(jcs_serialize(offer).encode("utf-8"))
    assert actual == target_bytes, f"Expected {target_bytes} bytes, got {actual}"
    return offer


def case(cid, kind, clause, quote, op, inp, expect=None, open_text=None, allow=None, regression=None):
    obj = {
        "id": cid,
        "kind": kind,
        "clause": clause,
        "quote": quote,
        "op": op,
        "input": inp,
    }
    if regression is not None:
        obj["regression"] = regression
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

    def add(kind, clause, quote, raw, expect=None, open_text=None, allow=None, regression=None):
        nonlocal n
        n += 1
        c.append(case(f"CAN-{n:03d}", kind, clause, quote, "canonical", {"raw": raw},
                      expect, open_text, allow, regression))

    cl_jcs = "wwaa-master-specification-v5.6.2.md folio 108 and ref [160]"
    q_jcs = "Use a conforming RFC 8785 serializer and validation profile. Python json.dumps(sort_keys=True) is not a general JCS implementation; Unicode key ordering and numeric rules differ."
    cl_ij = "wwaa-master-specification-v5.6.2.md ref [160]"
    q_ij = "I-JSON validation, ECMAScript number serialization and UTF-16 property ordering."
    cl_can = "PROFILE.md section 2, Canonical form and signature"
    q_can = "A record is JSON in UTF-8. Text that is not valid UTF-8, a byte order mark at the start, an escape for one half of a surrogate pair, a duplicate member name at any depth, arrays and objects nested more than 64 deep, a number outside the rule below and trailing data MUST be refused."
    cl_num = "PROFILE.md section 2, Fields (Every number)"
    q_num = "An integer written with digits only, without sign, fraction, exponent or leading zero, from 0 to 9007199254740991. Any other number, a number in quotes, and a Boolean in place of a number MUST be refused."
    cl_if_can = "INTERFACE.md, Operations (canonical)"
    q_if_can = "`raw`: JSON text whose numbers follow the number rule of the profile"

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

    # CAN-008: Safe unsigned integer boundaries 0 and 2^53 - 1 (no negative number per OP-01/OP-02).
    add("positive", cl_num, q_num, '{"max":9007199254740991,"zero":0}',
        {"status": "ok", "value": {"bytes": jcs_hex({"max": 9007199254740991, "zero": 0})}})

    # CAN-009 (OP-01 settled): integer 2^53 refused as MALFORMED.
    add("negative", cl_num, q_num, '{"n":9007199254740992}',
        {"status": "refused", "class": ["MALFORMED"]})

    # CAN-010 (OP-02 settled): float 1.0 refused as MALFORMED.
    add("negative", cl_num, q_num, '{"n":1.0}',
        {"status": "refused", "class": ["MALFORMED"]})

    # CAN-011 (OP-02 settled): exponent 1e3 refused as MALFORMED.
    add("negative", cl_num, q_num, '{"n":1e3}',
        {"status": "refused", "class": ["MALFORMED"]})

    # CAN-012 (OP-02 settled): fractional float 1.5 refused as MALFORMED.
    add("negative", cl_num, q_num, '{"n":1.5}',
        {"status": "refused", "class": ["MALFORMED"]})

    # CAN-013 (OP-02 settled): -0 refused as MALFORMED.
    add("negative", cl_num, q_num, '{"n":-0}',
        {"status": "refused", "class": ["MALFORMED"]})

    # CAN-014: Duplicate key at top level.
    add("negative", cl_can, q_can, '{"a":1,"a":2}',
        {"status": "refused", "class": ["MALFORMED"]})

    # CAN-015: Duplicate key hidden by unicode escape.
    add("negative", cl_can, q_can, '{"a":1,"\\u0061":2}',
        {"status": "refused", "class": ["MALFORMED"]})

    # CAN-016: Lone high surrogate forbidden by I-JSON / RFC 8785.
    add("negative", cl_ij, q_ij, '{"s":"\\ud800"}',
        {"status": "refused", "class": ["MALFORMED"]})

    # CAN-017..CAN-020: Invalid JSON syntax and trailing data.
    add("negative", cl_can, q_can, '{"a":1,}',
        {"status": "refused", "class": ["MALFORMED"]})

    add("negative", cl_can, q_can, '{"a":',
        {"status": "refused", "class": ["MALFORMED"]})

    add("negative", cl_can, q_can, '{"a":NaN}',
        {"status": "refused", "class": ["MALFORMED"]})

    add("negative", cl_can, q_can, '{"a":1} {"b":2}',
        {"status": "refused", "class": ["MALFORMED"]})

    # CAN-021..CAN-024: Additional rules from corrected PROFILE.md and INTERFACE.md.
    add("negative", cl_if_can, q_if_can, '{"n":-1}',
        {"status": "refused", "class": ["MALFORMED"]})

    add("negative", cl_can, q_can, '{"a":{"x":1,"x":2}}',
        {"status": "refused", "class": ["MALFORMED"]})

    add("negative", cl_num, q_num, '{"n":01}',
        {"status": "refused", "class": ["MALFORMED"]})

    add("negative", cl_num, q_num, '{"n":+1}',
        {"status": "refused", "class": ["MALFORMED"]})

    # --- XD-049: Nesting 64 vs 65 levels (arrays, objects, mixed, nonempty and empty) and BOM ---
    q_nest = q_can + " The outermost object is the first level."
    for builder in (nest_arrays, nest_objects, nest_mixed):
        for empty in (False, True):
            raw64 = builder(64, empty=empty)
            add("positive", cl_can, q_nest, raw64,
                {"status": "ok", "value": {"bytes": raw64.encode("utf-8").hex()}},
                regression="XD-049")
            raw65 = builder(65, empty=empty)
            add("negative", cl_can, q_nest, raw65,
                {"status": "refused", "class": ["MALFORMED"]},
                regression="XD-049")
    add("negative", cl_can, q_can, '\ufeff{"a":1}',
        {"status": "refused", "class": ["MALFORMED"]},
        regression="XD-049")

    return c


# ---------------------------------------------------------------------------
# 2. offer.json
# ---------------------------------------------------------------------------
def build_offer():
    c = []
    n = 0

    def add(kind, clause, quote, raw, expect=None, open_text=None, allow=None, regression=None):
        nonlocal n
        n += 1
        c.append(case(f"OFF-{n:03d}", kind, clause, quote, "offer.check", {"raw": raw},
                      expect, open_text, allow, regression))

    cl_s1 = "PROFILE.md section 1"
    cl_s2 = "PROFILE.md section 2"
    cl_can = "PROFILE.md section 2, Canonical form and signature"
    cl_fields = "PROFILE.md section 2, Fields"
    cl_wd = "PROFILE.md section 2, Updates and withdrawal"
    cl_ref = "PROFILE.md section 3, Classes of refusal"

    q_rec = "A record is one JSON object: the body below and exactly one more member, `signature`, a nonempty string."
    q_can = "A record is JSON in UTF-8. Text that is not valid UTF-8, a byte order mark at the start, an escape for one half of a surrogate pair, a duplicate member name at any depth, arrays and objects nested more than 64 deep, a number outside the rule below and trailing data MUST be refused."
    q_intact = "White space, member order and escapes can change on the way and carry no meaning."
    q_req = "Every member shown in the example is required. There are no defaults. `null` is never allowed. A body, a withdrawal and a rail with a member that this profile does not name MUST be refused."
    q_id = "An identifier: 1 to 256 characters, each from U+0021 to U+007E. Comparison is by exact bytes. There is no normalization."
    q_num = "An integer written with digits only, without sign, fraction, exponent or leading zero, from 0 to 9007199254740991. Any other number, a number in quotes, and a Boolean in place of a number MUST be refused."
    q_role_id = "The role is `service`, `adapter` or `settlement`."
    q_rel = "A label that already is a digest, written `sha256:` and 64 lowercase hexadecimal digits, needs no separate mapping."
    q_tr = "The transport is `MCP`, `A2A` or `HTTPS`, an adapter choice over an authorized HTTPS endpoint."
    q_eff = "A service or adapter declares `observe` or `execute`. A settlement operator declares `settle`."
    q_ep = "Begins with the lowercase text `https://`, followed by a host, optionally a colon and a port, and optionally a path that begins with `/`. The host consists of letters, digits, `.`, `-` and `_`, or it is an IPv6 address in square brackets without a zone. The port is a number from 1 to 65535, written with digits only and without a leading zero. The path contains none of the characters `@`, `?`, `#` and `\\`, and two hexadecimal digits follow each `%` in it."
    q_seq = "At least 1. The next record for the same (issuer, role, capability, audience) has any higher number."
    q_exp_t = "Unix seconds, exclusive. The offer is usable while the reader's clock is below this value."
    q_spon = "`true` or `false`."
    q_rails = "At most 16. The five members `rail_id`, `asset_id`, `exponent`, `proof_policy` and `finality` identify a rail, and no two rails of one offer agree in all five."
    q_exp = "The exponent is 0 to 18, and exactly 6 for `KNC-GENESIS`."
    q_rails_free = "An empty list on a service or adapter means no fee for this offering. It cannot authorize a later charge. A settlement offer has at least one rail."
    q_ops = "Lists of distinct identifiers, at most 32 each. `operations` MUST contain `status` and `reconcile`. For a service or adapter it names the operations that a settler has to support, and `allowed_issuers` names at least one accepted settler. For a settlement offer it names the supported operations, and `allowed_issuers` is empty."
    q_size = "The canonical form of a record has at most 131072 bytes. A larger one MUST be refused."
    q_wd = "The body of a withdrawal has exactly the members `profile`, `issuer`, `role`, `capability`, `audience`, `sequence` and `withdrawn`, with the value `true`. It has no expiry. It is valid state even when the consumer never saw an earlier offer."
    q_unsup = "Another version of this profile, any other `profile` value that is a valid identifier, or a requirement that the reader cannot check"

    # --- Positive baselines (OFF-001..OFF-006) ---
    add("positive", cl_s2, q_rec,
        raw_json(base_offer()), {"status": "ok", "value": {"kind": "offer", "body": {"issuer": "demo:service", "sequence": 1}}})

    add("positive", cl_fields, q_rails_free,
        raw_json(base_offer(rails=[])), {"status": "ok", "value": {"kind": "offer", "body": {"rails": []}}})

    add("positive", cl_fields, q_ops,
        raw_json(base_settlement()), {"status": "ok", "value": {"kind": "offer", "body": {"role": "settlement", "effect": "settle"}}})

    add("positive", cl_wd, q_wd,
        raw_json(base_withdrawal()), {"status": "ok", "value": {"kind": "withdrawal", "body": {"sequence": 2, "withdrawn": True}}})

    add("positive", cl_fields, q_tr,
        raw_json(base_offer(transport="MCP")), {"status": "ok", "value": {"kind": "offer", "body": {"transport": "MCP"}}})
    add("positive", cl_fields, q_tr,
        raw_json(base_offer(transport="A2A")), {"status": "ok", "value": {"kind": "offer", "body": {"transport": "A2A"}}})

    # --- Role against effect (OFF-007..OFF-014) ---
    add("positive", cl_fields, q_eff,
        raw_json(base_offer(role="service", effect="execute")), {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_fields, q_eff,
        raw_json(base_offer(role="service", effect="settle")), {"status": "refused", "class": ["MALFORMED"]})
    add("positive", cl_fields, q_eff,
        raw_json(base_offer(role="adapter", effect="observe")), {"status": "ok", "value": {"kind": "offer"}})
    add("positive", cl_fields, q_eff,
        raw_json(base_offer(role="adapter", effect="execute")), {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_fields, q_eff,
        raw_json(base_offer(role="adapter", effect="settle")), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_eff,
        raw_json(base_settlement(effect="observe")), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_eff,
        raw_json(base_settlement(effect="execute")), {"status": "refused", "class": ["MALFORMED"]})

    # Unknown role, effect, transport (OFF-014..OFF-016 in 1-indexed: wait, OFF-014 is role=oracle)
    add("negative", cl_fields, q_role_id,
        raw_json(base_offer(role="oracle")), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_eff,
        raw_json(base_offer(effect="delete")), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_tr,
        raw_json(base_offer(transport="GRPC")), {"status": "refused", "class": ["MALFORMED"]})

    # Unknown profile version (OFF-017..OFF-019).
    add("negative", cl_ref, q_unsup,
        raw_json(base_offer(profile="WWAP-SERVICE/0.2")), {"status": "refused", "class": ["UNSUPPORTED"]})
    add("negative", cl_ref, q_unsup,
        raw_json(base_offer(profile="WWAP-OTHER/0.1")), {"status": "refused", "class": ["UNSUPPORTED"]})
    add("negative", cl_ref, q_unsup,
        raw_json(base_withdrawal(profile="WWAP-SERVICE/0.2")), {"status": "refused", "class": ["UNSUPPORTED"]})

    # Missing required fields (offer top-level, rail sub-field).
    add("negative", cl_fields, q_req, "{}",
        {"status": "refused", "class": ["MALFORMED"]})
    for field in ["profile", "issuer", "role", "capability", "release", "audience",
                  "sequence", "expires", "transport", "endpoint", "terms", "proof",
                  "effect", "sponsored", "rails"]:
        o = base_offer()
        del o[field]
        add("negative", cl_fields, q_req, raw_json(o),
            {"status": "refused", "class": ["MALFORMED"]})

    for rfield in ["rail_id", "asset_id", "exponent", "proof_policy", "finality", "operations", "allowed_issuers"]:
        r = base_rail()
        del r[rfield]
        add("negative", cl_fields, q_req,
            raw_json(base_offer(rails=[r])), {"status": "refused", "class": ["MALFORMED"]})

    # Explicit null in fields.
    for field in ["issuer", "sequence", "expires", "sponsored", "rails", "endpoint"]:
        o = base_offer(**{field: None})
        add("negative", cl_fields, q_req, raw_json(o),
            {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_req,
        raw_json(base_offer(rails=[None])), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_req,
        raw_json(base_offer(rails=[base_rail(asset_id=None)])), {"status": "refused", "class": ["MALFORMED"]})

    # Empty lists / objects for rails, operations, allowed_issuers.
    add("negative", cl_fields, q_req,
        raw_json(base_offer(rails=[{}])), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_ops,
        raw_json(base_offer(rails=[base_rail(allowed_issuers=[])])), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_ops,
        raw_json(base_settlement(rails=[base_rail(allowed_issuers=["demo:settlement"])])), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_ops,
        raw_json(base_offer(rails=[base_rail(operations=[])])), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_ops,
        raw_json(base_settlement(rails=[base_rail(operations=[])])), {"status": "refused", "class": ["MALFORMED"]})

    # OFF-056 (OP-03 settled): adapter with empty rails is a free adapter, ok.
    add("positive", cl_fields, q_rails_free,
        raw_json(base_offer(role="adapter", rails=[])),
        {"status": "ok", "value": {"kind": "offer", "body": {"role": "adapter", "rails": []}}})

    # OFF-057 (OP-03 settled): settlement with empty rails is MALFORMED.
    add("negative", cl_fields, q_rails_free,
        raw_json(base_settlement(rails=[])),
        {"status": "refused", "class": ["MALFORMED"]})

    # OFF-058 (OP-04 settled): operations without status or reconcile is MALFORMED.
    add("negative", cl_fields, q_ops,
        raw_json(base_offer(rails=[base_rail(operations=["reserve"])])),
        {"status": "refused", "class": ["MALFORMED"]})

    # Unknown / extra fields in offer, rail, unsigned body with signature.
    o_extra = base_offer()
    o_extra["extra"] = "nope"
    add("negative", cl_fields, q_req, raw_json(o_extra), {"status": "refused", "class": ["MALFORMED"]})

    r_extra = base_rail()
    r_extra["network"] = "mainnet"
    add("negative", cl_fields, q_req, raw_json(base_offer(rails=[r_extra])),
        {"status": "refused", "class": ["MALFORMED"]})

    o_sig = base_offer()
    o_sig["signature"] = "00" * 64
    add("negative", cl_fields, q_req, raw_json(o_sig), {"status": "refused", "class": ["MALFORMED"]})

    # Duplicate keys in offer, rail, withdrawal, and escaped duplicate key.
    raw_dup = raw_json(base_offer())[:-1] + ',"sequence":2}'
    add("negative", cl_can, q_can, raw_dup, {"status": "refused", "class": ["MALFORMED"]})

    raw_dup_esc = raw_json(base_offer())[:-1] + ',"\\u0073equence":1}'
    add("negative", cl_can, q_can, raw_dup_esc, {"status": "refused", "class": ["MALFORMED"]})

    raw_rail_dup = raw_json(base_offer()).replace('"exponent":6', '"exponent":6,"exponent":6')
    add("negative", cl_can, q_can, raw_rail_dup, {"status": "refused", "class": ["MALFORMED"]})

    raw_wd_dup = raw_json(base_withdrawal())[:-1] + ',"withdrawn":true}'
    add("negative", cl_can, q_can, raw_wd_dup, {"status": "refused", "class": ["MALFORMED"]})

    # Unicode escapes for valid ASCII in keys, identifiers, and URLs (positive).
    raw_esc_ok = raw_json(base_offer()).replace('"demo:service"', '"demo:\\u0073ervice"').replace(
        '"https://service.example/api"', '"https:\\/\\/service.example\\/api"'
    ).replace('"issuer"', '"\\u0069ssuer"')
    add("positive", cl_s1, q_intact, raw_esc_ok,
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
        add("negative", cl_fields, q_id, raw_json(base_offer(**{field: val})),
            {"status": "refused", "class": ["MALFORMED"]})

    # Non-ASCII and invisible chars inside rail identifiers.
    for rfield, val in [
        ("rail_id", "rail\u200bid"),
        ("asset_id", "KNC\u00e9"),
        ("proof_policy", "book v1"),
        ("finality", "booked\u0000"),
    ]:
        add("negative", cl_fields, q_id, raw_json(base_offer(rails=[base_rail(**{rfield: val})])),
            {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_id, raw_json(base_offer(rails=[base_rail(operations=["status", "reconcile", "op\u200b1"])])),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_id, raw_json(base_offer(rails=[base_rail(allowed_issuers=["demo:\u00e9"])])),
        {"status": "refused", "class": ["MALFORMED"]})

    # Identifier lengths: 1, 256 (positive), 257 (negative).
    add("positive", cl_fields, q_id, raw_json(base_offer(issuer="a", capability="b", release="c", audience="d", terms="e", proof="f")),
        {"status": "ok", "value": {"kind": "offer"}})
    id256 = "x" * 256
    id257 = "x" * 257
    add("positive", cl_fields, q_id, raw_json(base_offer(issuer=id256, capability=id256, release=id256, audience=id256, terms=id256, proof=id256)),
        {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_fields, q_id, raw_json(base_offer(issuer=id257)),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_id, raw_json(base_offer(capability=id257)),
        {"status": "refused", "class": ["MALFORMED"]})
    add("positive", cl_fields, q_id, raw_json(base_offer(rails=[base_rail(rail_id=id256, asset_id=id256, exponent=2, proof_policy=id256, finality=id256, operations=["status", "reconcile", id256], allowed_issuers=[id256])])),
        {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_fields, q_id, raw_json(base_offer(rails=[base_rail(rail_id=id257)])),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_id, raw_json(base_offer(rails=[base_rail(operations=["status", "reconcile", id257])])),
        {"status": "refused", "class": ["MALFORMED"]})

    # Sequence 0, -1, 2^53 - 1, 2^53; expires 2^53 - 1, 2^53, -1, 0.
    add("negative", cl_fields, q_seq, raw_json(base_offer(sequence=0)), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_num, raw_json(base_offer(sequence=-1)), {"status": "refused", "class": ["MALFORMED"]})
    add("positive", cl_fields, q_num, raw_json(base_offer(sequence=9007199254740991, expires=9007199254740991)),
        {"status": "ok", "value": {"kind": "offer", "body": {"sequence": 9007199254740991, "expires": 9007199254740991}}})
    add("negative", cl_fields, q_num, raw_json(base_offer(sequence=9007199254740992)),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_num, raw_json(base_offer(expires=9007199254740992)),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_num, raw_json(base_offer(expires=-1)),
        {"status": "refused", "class": ["MALFORMED"]})

    # OFF-098 (OP-05 settled): expires: 0 is a well formed number, ok.
    add("positive", cl_fields, q_num, raw_json(base_offer(expires=0)),
        {"status": "ok", "value": {"kind": "offer", "body": {"expires": 0}}})

    # OFF-099..OFF-102 (OP-06 settled): floats and exponent notation refused as MALFORMED.
    add("negative", cl_fields, q_num, raw_json(base_offer()).replace('"sequence":1', '"sequence":1.5'),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_num, raw_json(base_offer()).replace('"sequence":1', '"sequence":1.0'),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_num, raw_json(base_offer()).replace('"expires":2000000000', '"expires":1e3'),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_num, raw_json(base_offer()).replace('"exponent":6', '"exponent":6.0'),
        {"status": "refused", "class": ["MALFORMED"]})

    # Numbers as text, numbers for booleans, booleans for numbers.
    add("negative", cl_fields, q_num, raw_json(base_offer(sequence="1")), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_num, raw_json(base_offer(expires="2000000000")), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_num, raw_json(base_offer(rails=[base_rail(exponent="6")])), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_spon, raw_json(base_offer(sponsored=0)), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_spon, raw_json(base_offer(sponsored=1)), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_spon, raw_json(base_offer(sponsored="false")), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_num, raw_json(base_offer(sequence=True)), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_num, raw_json(base_offer(expires=True)), {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_num, raw_json(base_offer(rails=[base_rail(asset_id="fiat:JPY", exponent=False)])), {"status": "refused", "class": ["MALFORMED"]})

    # Exponents: 0, 18 (positive), 19, -1 (negative), KNC-GENESIS with 8 and 0 (negative).
    add("positive", cl_fields, q_exp, raw_json(base_offer(rails=[base_rail(asset_id="fiat:JPY", exponent=0)])),
        {"status": "ok", "value": {"kind": "offer"}})
    add("positive", cl_fields, q_exp, raw_json(base_offer(rails=[base_rail(asset_id="asset:ETH", exponent=18)])),
        {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_fields, q_exp, raw_json(base_offer(rails=[base_rail(asset_id="asset:ETH", exponent=19)])),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_exp, raw_json(base_offer(rails=[base_rail(asset_id="asset:ETH", exponent=-1)])),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_exp, raw_json(base_offer(rails=[base_rail(asset_id="KNC-GENESIS", exponent=8)])),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_exp, raw_json(base_offer(rails=[base_rail(asset_id="KNC-GENESIS", exponent=0)])),
        {"status": "refused", "class": ["MALFORMED"]})

    # 16 vs 17 rails; 32 vs 33 operations; 32 vs 33 allowed_issuers.
    rails16 = [base_rail(rail_id=f"rail-{i}") for i in range(16)]
    rails17 = [base_rail(rail_id=f"rail-{i}") for i in range(17)]
    add("positive", cl_fields, q_rails, raw_json(base_offer(rails=rails16)), {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_fields, q_rails, raw_json(base_offer(rails=rails17)), {"status": "refused", "class": ["MALFORMED"]})

    ops32 = ["status", "reconcile"] + [f"op-{i}" for i in range(30)]
    ops33 = ["status", "reconcile"] + [f"op-{i}" for i in range(31)]
    add("positive", cl_fields, q_ops, raw_json(base_offer(rails=[base_rail(operations=ops32)])), {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_fields, q_ops, raw_json(base_offer(rails=[base_rail(operations=ops33)])), {"status": "refused", "class": ["MALFORMED"]})

    iss32 = [f"demo:settle-{i}" for i in range(32)]
    iss33 = [f"demo:settle-{i}" for i in range(33)]
    add("positive", cl_fields, q_ops, raw_json(base_offer(rails=[base_rail(allowed_issuers=iss32)])), {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_fields, q_ops, raw_json(base_offer(rails=[base_rail(allowed_issuers=iss33)])), {"status": "refused", "class": ["MALFORMED"]})

    # OFF-124..OFF-127 (OP-07 settled): duplicate rails (same five members) and duplicate list entries refused as MALFORMED.
    add("negative", cl_fields, q_rails, raw_json(base_offer(rails=[base_rail(), base_rail()])),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_rails,
        raw_json(base_offer(rails=[base_rail(operations=["status", "reconcile"]), base_rail(operations=["status", "reconcile", "refund"])])),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_ops,
        raw_json(base_offer(rails=[base_rail(operations=["status", "reconcile", "status"])])),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_ops,
        raw_json(base_offer(rails=[base_rail(allowed_issuers=["demo:settlement", "demo:settlement"])])),
        {"status": "refused", "class": ["MALFORMED"]})

    # Endpoint URL forms (OFF-128..OFF-145; OFF-130..OFF-133 settled per OP-08).
    add("positive", cl_fields, q_ep, raw_json(base_offer(endpoint="https://service.example:8443/v1/examine")),
        {"status": "ok", "value": {"kind": "offer"}})
    add("positive", cl_fields, q_ep, raw_json(base_offer(endpoint="https://service.example")),
        {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_fields, q_ep, raw_json(base_offer(endpoint="https://service.example/api?v=1")),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_ep, raw_json(base_offer(endpoint="https://service.example/api#frag")),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_ep, raw_json(base_offer(endpoint="HTTPS://service.example/api")),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_id, raw_json(base_offer(endpoint="https://service.example/caf\u00e9")),
        {"status": "refused", "class": ["MALFORMED"]})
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
        add("negative", cl_fields, q_ep, raw_json(base_offer(endpoint=bad_url)),
            {"status": "refused", "class": ["MALFORMED"]})

    # Withdrawals (OFF-146..OFF-160; OFF-147 settled per OP-09).
    add("negative", cl_fields, q_seq, raw_json(base_withdrawal(sequence=0)),
        {"status": "refused", "class": ["MALFORMED"]})
    add("positive", cl_wd, q_wd, raw_json(base_withdrawal(sequence=1)),
        {"status": "ok", "value": {"kind": "withdrawal", "body": {"sequence": 1, "withdrawn": True}}})
    add("negative", cl_wd, q_wd, raw_json(base_withdrawal(withdrawn=False)),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_wd, q_wd, raw_json(base_withdrawal(withdrawn="true")),
        {"status": "refused", "class": ["MALFORMED"]})

    for wextra_k, wextra_v in [("expires", 2000000000), ("endpoint", "https://service.example/api"), ("release", "v1"), ("extra", 1)]:
        w = base_withdrawal()
        w[wextra_k] = wextra_v
        add("negative", cl_wd, q_wd, raw_json(w), {"status": "refused", "class": ["MALFORMED"]})

    for wmiss in ["profile", "issuer", "role", "capability", "audience", "sequence"]:
        w = base_withdrawal()
        del w[wmiss]
        add("negative", cl_wd, q_wd, raw_json(w), {"status": "refused", "class": ["MALFORMED"]})

    o_mixed = base_offer()
    o_mixed["withdrawn"] = True
    add("negative", cl_wd, q_wd, raw_json(o_mixed), {"status": "refused", "class": ["MALFORMED"]})

    # --- New cases for corrected specification rules (OFF-161..OFF-183) ---
    # OFF-161 (XD-002): Reordered keys and whitespace accepted in offer.check.
    reordered_offer = {k: base_offer()[k] for k in reversed(list(base_offer().keys()))}
    add("positive", cl_s1, q_intact, json.dumps(reordered_offer, indent=2),
        {"status": "ok", "value": {"kind": "offer", "body": {"issuer": "demo:service", "sequence": 1}}},
        regression="XD-002")

    # OFF-162: Reordered keys and whitespace accepted for withdrawal.
    reordered_wd = {k: base_withdrawal()[k] for k in reversed(list(base_withdrawal().keys()))}
    add("positive", cl_s1, q_intact, json.dumps(reordered_wd, indent=2),
        {"status": "ok", "value": {"kind": "withdrawal", "body": {"sequence": 2, "withdrawn": True}}})

    # OFF-163: sponsored: true accepted.
    add("positive", cl_fields, q_spon, raw_json(base_offer(sponsored=True)),
        {"status": "ok", "value": {"kind": "offer", "body": {"sponsored": True}}})

    # OFF-164..OFF-165: Missing status only, missing reconcile only.
    add("negative", cl_fields, q_ops, raw_json(base_offer(rails=[base_rail(operations=["reconcile"])])),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_ops, raw_json(base_offer(rails=[base_rail(operations=["status"])])),
        {"status": "refused", "class": ["MALFORMED"]})

    # OFF-166: Adapter with paid rail and empty allowed_issuers refused.
    add("negative", cl_fields, q_ops, raw_json(base_offer(role="adapter", rails=[base_rail(allowed_issuers=[])])),
        {"status": "refused", "class": ["MALFORMED"]})

    # OFF-167: Two rails differing in only one of the five identifying members (finality) accepted.
    add("positive", cl_fields, q_rails,
        raw_json(base_offer(rails=[base_rail(finality="booked"), base_rail(finality="final")])),
        {"status": "ok", "value": {"kind": "offer"}})

    # OFF-168: Identifier ASCII boundary characters U+0021 '!' and U+007E '~' accepted.
    add("positive", cl_fields, q_id, raw_json(base_offer(release="!release~1", terms="!t~", proof="!p~")),
        {"status": "ok", "value": {"kind": "offer", "body": {"release": "!release~1"}}})

    # OFF-169: sha256 digest labels for release, terms and proof accepted.
    d_rel = "sha256:" + ("a" * 64)
    d_trm = "sha256:" + ("b" * 64)
    d_prf = "sha256:" + ("c" * 64)
    add("positive", cl_fields, q_rel, raw_json(base_offer(release=d_rel, terms=d_trm, proof=d_prf)),
        {"status": "ok", "value": {"kind": "offer", "body": {"release": d_rel, "terms": d_trm, "proof": d_prf}}})

    # OFF-170..OFF-178: Endpoint port limits, backslash, percent before/in path, length 256/257.
    add("positive", cl_fields, q_ep, raw_json(base_offer(endpoint="https://service.example:1/api")),
        {"status": "ok", "value": {"kind": "offer"}})
    add("positive", cl_fields, q_ep, raw_json(base_offer(endpoint="https://service.example:65535/api")),
        {"status": "ok", "value": {"kind": "offer"}})
    add("positive", cl_fields, q_ep, raw_json(base_offer(endpoint="https://service.example/api%20v1")),
        {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_fields, q_ep, raw_json(base_offer(endpoint="https://service.example\\api")),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_ep, raw_json(base_offer(endpoint="https://service%2eexample/api")),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_ep, raw_json(base_offer(endpoint="https://service.example:0/api")),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_ep, raw_json(base_offer(endpoint="https://service.example:65536/api")),
        {"status": "refused", "class": ["MALFORMED"]})
    ep_prefix = "https://service.example/"
    add("positive", cl_fields, q_id, raw_json(base_offer(endpoint=ep_prefix + "a" * (256 - len(ep_prefix)))),
        {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_fields, q_id, raw_json(base_offer(endpoint=ep_prefix + "a" * (257 - len(ep_prefix)))),
        {"status": "refused", "class": ["MALFORMED"]})

    # OFF-179..OFF-181: -0, leading zero, trailing data.
    add("negative", cl_fields, q_num, raw_json(base_offer()).replace('"expires":2000000000', '"expires":-0'),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_fields, q_num, raw_json(base_offer()).replace('"sequence":1', '"sequence":01'),
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_can, q_can, raw_json(base_offer()) + " {}",
        {"status": "refused", "class": ["MALFORMED"]})

    # OFF-182..OFF-183: Canonical size limit 131072 bytes (at limit and one above).
    add("positive", cl_s2, q_size, jcs_serialize(make_sized_offer(131072)),
        {"status": "ok", "value": {"kind": "offer"}})
    add("negative", cl_s2, q_size, jcs_serialize(make_sized_offer(131073)),
        {"status": "refused", "class": ["MALFORMED"]})


    # --- Cases from generated inputs: which class a profile value gets (XD-021). ---
    for value, kind in [("", "MALFORMED"), ("WWAP-SERVICE/0.1 ", "MALFORMED"), ("a\u200bb", "MALFORMED"),
                        ("WWAP-SERVICE/", "UNSUPPORTED"), ("WWAP-SERVICE/x", "UNSUPPORTED")]:
        add("negative", cl_ref, "any other `profile` value that is a valid identifier",
            raw_json(base_withdrawal(profile=value)), {"status": "refused", "class": [kind]}, regression="XD-021")

    # --- XD-041: 1 MiB text limit (1048576 vs 1048577 bytes) for offer and withdrawal in offer.check ---
    q_text_limit = "The text of a single record has at most 1048576 bytes as received. A longer one MUST be refused as malformed without being read, and it changes nothing. This limit holds in every version of this profile."
    add("positive", cl_s2, q_text_limit, pad_ref(base_offer(), 1048576),
        {"status": "ok", "value": {"kind": "offer", "body": {"issuer": "demo:service", "sequence": 1}}},
        regression="XD-041")
    add("negative", cl_s2, q_text_limit, pad_ref(base_offer(), 1048577),
        {"status": "refused", "class": ["MALFORMED"]}, regression="XD-041")
    add("positive", cl_s2, q_text_limit, pad_ref(base_withdrawal(), 1048576),
        {"status": "ok", "value": {"kind": "withdrawal", "body": {"sequence": 2, "withdrawn": True}}},
        regression="XD-041")
    add("negative", cl_s2, q_text_limit, pad_ref(base_withdrawal(), 1048577),
        {"status": "refused", "class": ["MALFORMED"]}, regression="XD-041")
    add("negative", cl_ref,
        "`MALFORMED`: its text is longer than the limit or cannot be read, or a member that every version keeps is missing or malformed. This comes first, also when `profile` names something else.",
        pad_ref(base_offer(profile="WWAP-OTHER/0.1"), 1048577),
        {"status": "refused", "class": ["MALFORMED"]}, regression="XD-041")

    # --- XD-045: Endpoint rules for host, IPv6, port and path on both sides of each limit ---
    good_endpoints = [
        "https://A-z_0.9.example/api",
        "https://192.0.2.1/api",
        "https://a_b-c.example",
        "https://[::1]/api",
        "https://[2001:db8::1]:8443/api",
        "https://[2001:db8:0:0:0:0:2:1]",
        "https://[::ffff:192.0.2.1]/api",
        "https://service.example/",
        "https://service.example/%00%af%AF%90",
        "https://service.example/a!b~c$d/e",
    ]
    for url in good_endpoints:
        add("positive", cl_fields, q_ep, raw_json(base_offer(endpoint=url)),
            {"status": "ok", "value": {"kind": "offer", "body": {"endpoint": url}}},
            regression="XD-045")

    bad_endpoints = [
        "https://a!b.example/api",
        "https://a~b.example/api",
        "https://a$b.example/api",
        "https://a,b.example/api",
        "https://a:b.example/api",
        "https://[fe80::1%25eth0]/api",
        "https://[fe80::1%eth0]/api",
        "https://[::1/api",
        "https://::1]/api",
        "https://[]/api",
        "https://[not::ipv6::addr]/api",
        "https://[::1]extra/api",
        "https://service.example:/api",
        "https://service.example:08/api",
        "https://service.example:0443/api",
        "https://service.example:+443/api",
        "https://service.example:-1/api",
        "https://service.example:443a/api",
        "https://[::1]:0443/api",
        "https://service.example/@me",
        "https://service.example/a\\b",
        "https://service.example/%",
        "https://service.example/%2",
        "https://service.example/%2g",
        "https://service.example/%G0",
        "https://service.example/a%20b%",
    ]
    for url in bad_endpoints:
        add("negative", cl_fields, q_ep, raw_json(base_offer(endpoint=url)),
            {"status": "refused", "class": ["MALFORMED"]}, regression="XD-045")

    # --- XD-049: Byte order mark at start of unsigned offer ---
    add("negative", cl_can, q_can, "\ufeff" + raw_json(base_offer()),
        {"status": "refused", "class": ["MALFORMED"]}, regression="XD-049")

    return c


# ---------------------------------------------------------------------------
# 3. signature.json
# ---------------------------------------------------------------------------
def build_signature():
    c = []
    n = 0

    def add(kind, clause, quote, op, inp, expect=None, open_text=None, allow=None, regression=None):
        nonlocal n
        n += 1
        c.append(case(f"SIG-{n:03d}", kind, clause, quote, op, inp, expect, open_text, allow, regression))

    cl_s1 = "PROFILE.md section 1"
    cl_s2 = "PROFILE.md section 2"
    cl_sig = "PROFILE.md section 2, Canonical form and signature"
    cl_ref = "PROFILE.md section 3, Classes of refusal"
    cl_if = "INTERFACE.md, The authentication profile of the suite"
    cl_if_ops = "INTERFACE.md, Operations"

    q_rec = "A record is one JSON object: the body below and exactly one more member, `signature`, a nonempty string."
    q_can = "A record is JSON in UTF-8. Text that is not valid UTF-8, a byte order mark at the start, an escape for one half of a surrogate pair, a duplicate member name at any depth, arrays and objects nested more than 64 deep, a number outside the rule below and trailing data MUST be refused."
    q_intact = "A record is intact when its canonical form and its signature are unchanged. White space, member order and escapes can change on the way and carry no meaning."
    q_si = "The signing input is the ASCII value of `profile`, one zero byte, and the canonical form of the record without `signature`. There is no line end after it."
    q_auth = "A valid signature by a key that the authentication profile does not bind to this `issuer`, `role`, `capability` and `audience` does not authenticate the record."
    q_size = "The canonical form of a record has at most 131072 bytes. A larger one MUST be refused."
    q_unsup = "Another version of this profile, any other `profile` value that is a valid identifier, or a requirement that the reader cannot check"
    q_if_auth = "An issuer without an entry, another role, another audience, another capability or another key is `UNAUTHENTIC`."
    q_if_hex = "the signature in lowercase hexadecimal (128 characters)."

    # --- offer.signing_input known exact bytes ---
    std_offer = base_offer()
    add("positive", cl_sig, q_si, "offer.signing_input", {"raw": raw_json(std_offer)},
        {"status": "ok", "value": {"bytes": signing_input_hex(std_offer)}})

    pretty_offer = json.dumps(std_offer, indent=2, sort_keys=False)
    add("positive", cl_sig, q_si, "offer.signing_input", {"raw": pretty_offer},
        {"status": "ok", "value": {"bytes": signing_input_hex(std_offer)}})

    std_wd = base_withdrawal()
    add("positive", cl_sig, q_si, "offer.signing_input", {"raw": raw_json(std_wd)},
        {"status": "ok", "value": {"bytes": signing_input_hex(std_wd)}})

    add("negative", cl_ref, q_unsup,
        "offer.signing_input", {"raw": raw_json(base_offer(profile="WWAP-SERVICE/0.2"))},
        {"status": "refused", "class": ["UNSUPPORTED"]})

    # --- offer.sign round-trip checks ---
    add("positive", cl_sig, q_si, "offer.sign",
        {"raw": raw_json(std_offer), "secret_key": KEYS["service_a"]["seed"]},
        {"status": "ok", "value": {"record": {"$type": "nonempty_str"}}})
    add("positive", cl_sig, q_si, "offer.sign",
        {"raw": raw_json(std_wd), "secret_key": KEYS["service_a"]["seed"]},
        {"status": "ok", "value": {"record": {"$type": "nonempty_str"}}})
    add("negative", cl_if_ops, "`secret_key`: 32-byte seed as hex", "offer.sign",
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

    # SIG-010 (XD-002): Reformatting JSON whitespace/key order after signing still verifies.
    add("positive", cl_s1, q_intact, "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "reformat"}]), "trust": trust_std},
        {"status": "ok", "value": {"kind": "offer", "body": {"issuer": "demo:service"}}},
        regression="XD-002")

    # Key rotation: issuer has two trusted keys, signed with the second key.
    trust_rot = [
        {"issuer": "demo:service", "public_key": PUB_OTHER_A, "roles": ["service"], "audiences": ["demo"]},
        {"issuer": "demo:service", "public_key": PUB_SERVICE_A, "roles": ["service"], "audiences": ["demo"]},
    ]
    add("positive", cl_sig, q_auth, "offer.verify",
        {"record": sign_ref(std_offer, "service_a"), "trust": trust_rot},
        {"status": "ok", "value": {"kind": "offer", "body": {"issuer": "demo:service"}}})

    # --- Tampering of EACH member after signing ---
    trust_wide = [
        {"issuer": "demo:service", "public_key": PUB_SERVICE_A, "roles": ["service", "adapter"], "audiences": ["demo", "demo2"]},
        {"issuer": "demo:service-b", "public_key": PUB_SERVICE_A, "roles": ["service"], "audiences": ["demo"]},
    ]
    tamper_offer = base_offer(rails=[base_rail(asset_id="fiat:USD", exponent=2)])

    offer_tampers = [
        ("profile", ["profile"], "WWAP-SERVICE/0.2", ["UNAUTHENTIC"]),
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
    for _label, path, new_val, classes in offer_tampers:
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
        {"status": "refused", "class": ["UNAUTHENTIC"]})
    add("negative", cl_s2, q_rec,
        "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "delete", "path": ["signature"]}]), "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]})
    add("negative", cl_sig, q_can,
        "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "replace_raw", "old": '"signature":', "new": '"signature":"' + ("00" * 64) + '","signature":'}]),
         "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]})

    # SIG-042 (OP-10 settled): uppercase hexadecimal signature refused as UNAUTHENTIC.
    add("negative", cl_if, q_if_hex, "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "upper_sig"}]), "trust": trust_std},
        {"status": "refused", "class": ["UNAUTHENTIC"]})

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
    wrong_domain_rec = dict(std_offer)
    wrong_domain_rec["signature"] = KEYS["service_a"]["signature"]
    add("negative", cl_sig, q_si, "offer.verify",
        {"record": raw_json(wrong_domain_rec), "trust": trust_std},
        {"status": "refused", "class": ["UNAUTHENTIC"]})

    add("negative", cl_sig, q_si, "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "set", "path": ["profile"], "value": "WWAP-OTHER/0.1"}]),
         "trust": trust_std},
        {"status": "refused", "class": ["UNSUPPORTED"]})

    # --- New signature cases (SIG-049..SIG-054) ---
    add("negative", cl_s2, q_rec, "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "set", "path": ["signature"], "value": ""}]),
         "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]})

    add("negative", cl_s2, q_rec, "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "set", "path": ["signature"], "value": 123}]),
         "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]})

    add("negative", cl_sig, q_can, "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "append_raw", "suffix": " {}"}]),
         "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]})

    # SIG-052..SIG-053: Canonical signed record size limit 131072 (exact) vs 131073 (one above).
    # Adding ,"signature":"<128 hex>" to a canonical body adds exactly 143 bytes.
    body_131072 = make_sized_offer(131072 - 143)
    rec_131072_check = presign_record(body_131072, "service_a")
    assert len(rec_131072_check.encode("utf-8")) == 131072
    add("positive", cl_s2, q_size, "offer.verify",
        {"record": sign_ref(body_131072, "service_a"), "trust": trust_std},
        {"status": "ok", "value": {"kind": "offer", "body": {"issuer": "demo:service"}}})

    body_131073 = make_sized_offer(131073 - 143)
    rec_131073 = presign_record(body_131073, "service_a")
    assert len(rec_131073.encode("utf-8")) == 131073
    add("negative", cl_s2, q_size, "offer.verify",
        {"record": rec_131073, "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]})

    # SIG-054: Malformed body in offer.signing_input.
    bad_body = base_offer()
    del bad_body["issuer"]
    add("negative", "PROFILE.md section 2, Fields",
        "Every member shown in the example is required. There are no defaults. `null` is never allowed.",
        "offer.signing_input", {"raw": raw_json(bad_body)},
        {"status": "refused", "class": ["MALFORMED"]})

    # Which class decides when several fit (XD-035).
    def first(quote, record, wanted):
        add("negative", cl_ref, quote, "offer.verify", {"record": record, "trust": trust_std},
            {"status": "refused", "class": [wanted]}, regression="XD-035")

    cl_ref = "PROFILE.md section 3, Classes of refusal"
    broken_sig = {"signature": "00" * 64}
    unknown = presign_record({"profile": "WWAP-SERVICE/0.2", **{k: base_offer()[k] for k in KEY_MEMBERS}}, "service_a")
    first("`UNAUTHENTIC`: it has no accepted signature.", jcs_serialize(json.loads(rec_131073) | broken_sig), "UNAUTHENTIC")
    first("`UNAUTHENTIC`: it has no accepted signature.", jcs_serialize(json.loads(unknown) | broken_sig), "UNAUTHENTIC")
    first("`UNSUPPORTED`: it belongs to another version of this profile.",
          presign_record(body_131073 | {"profile": "WWAP-SERVICE/0.2"}, "service_a"), "UNSUPPORTED")
    first("`UNSUPPORTED`: its `profile` value names no version of this profile, so its signing input is unknown.",
          jcs_serialize(base_offer() | {"profile": "WWAP-OTHER/0.1"} | broken_sig), "UNSUPPORTED")
    q_kept = "`MALFORMED`: its text is longer than the limit or cannot be read, or a member that every version keeps is missing or malformed. This comes first, also when `profile` names something else."
    first(q_kept, jcs_serialize(base_offer() | {"sequence": 0} | broken_sig), "MALFORMED")
    first(q_kept, presign_record({k: v for k, v in json.loads(unknown).items() if k != "signature"} | {"sequence": None}, "service_a"), "MALFORMED")

    # Any nonempty text is a signature, and only the authentication profile judges it (XD-040).
    for text in (" ", "xyz", "SYNTHETIC-PLACEHOLDER"):
        add("negative", cl_if, "Any other nonempty text is a signature that nobody accepts, so its record is `UNAUTHENTIC`.", "offer.verify",
            {"record": jcs_serialize(base_offer() | {"signature": text}), "trust": trust_std},
            {"status": "refused", "class": ["UNAUTHENTIC"]}, regression="XD-040")

    # --- XD-041: 1 MiB text limit (1048576 vs 1048577 bytes) in offer.verify ---
    q_text_limit = "The text of a single record has at most 1048576 bytes as received. A longer one MUST be refused as malformed without being read, and it changes nothing. This limit holds in every version of this profile."
    add("positive", cl_s2, q_text_limit, "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "pad_bytes", "bytes": 1048576}]), "trust": trust_std},
        {"status": "ok", "value": {"kind": "offer", "body": {"issuer": "demo:service", "sequence": 1}}},
        regression="XD-041")
    add("negative", cl_s2, q_text_limit, "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "pad_bytes", "bytes": 1048577}]), "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]}, regression="XD-041")
    add("positive", cl_s2, q_text_limit, "offer.verify",
        {"record": sign_ref(std_wd, "service_a", patch=[{"op": "pad_bytes", "bytes": 1048576}]), "trust": trust_std},
        {"status": "ok", "value": {"kind": "withdrawal", "body": {"sequence": 2, "withdrawn": True}}},
        regression="XD-041")
    add("negative", cl_s2, q_text_limit, "offer.verify",
        {"record": sign_ref(std_wd, "service_a", patch=[{"op": "pad_bytes", "bytes": 1048577}]), "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]}, regression="XD-041")
    add("negative", cl_ref, q_kept, "offer.verify",
        {"record": pad_ref(jcs_serialize(base_offer(profile="WWAP-OTHER/0.1") | broken_sig), 1048577), "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]}, regression="XD-041")

    # --- XD-042: Signed records with numbers outside the rule (this version & later version, nested) and null in later version ---
    q_read_all = q_can + " The outermost object is the first level. These rules for reading hold in every version of this profile. A record that breaks one of them cannot be read."
    q_v2_null = "A later version can have other members and can allow `null` in them."
    v2_base = {"profile": "WWAP-SERVICE/0.2", **{k: base_offer()[k] for k in KEY_MEMBERS}, "sequence": 2}
    add("negative", cl_sig, q_read_all, "offer.verify",
        {"record": presign_careless(base_offer(sequence=2, expires=-1), "service_a"), "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]}, regression="XD-042")
    add("negative", cl_sig, q_read_all, "offer.verify",
        {"record": presign_careless(base_offer(sequence=2, expires=2000000000), "service_a",
                                    raw_replace=('"expires":2000000000', '"expires":2000000000.0')),
         "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]}, regression="XD-042")
    add("negative", cl_sig, q_read_all, "offer.verify",
        {"record": presign_careless(base_offer(sequence=2, expires=9007199254740992), "service_a"), "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]}, regression="XD-042")
    add("negative", cl_sig, q_read_all, "offer.verify",
        {"record": presign_careless(v2_base | {"extra": 1.5}, "service_a"), "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]}, regression="XD-042")
    add("negative", cl_sig, q_read_all, "offer.verify",
        {"record": presign_careless(v2_base | {"extra": -1}, "service_a"), "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]}, regression="XD-042")
    add("negative", cl_sig, q_read_all, "offer.verify",
        {"record": presign_careless(v2_base | {"extra": {"nested": [1, 1.5]}}, "service_a"), "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]}, regression="XD-042")
    add("negative", cl_sig, q_read_all, "offer.verify",
        {"record": presign_careless(v2_base | {"extra": {"nested": 0}}, "service_a",
                                    raw_replace=('"nested":0', '"nested":-0')),
         "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]}, regression="XD-042")
    add("negative", "PROFILE.md section 2, Updates and withdrawal", q_v2_null, "offer.verify",
        {"record": presign_record(v2_base | {"extra": None}, "service_a"), "trust": trust_std},
        {"status": "refused", "class": ["UNSUPPORTED"]}, regression="XD-042")

    # --- XD-049: BOM and 64/65-level nesting in signed records ---
    add("negative", cl_sig, q_can, "offer.verify",
        {"record": sign_ref(std_offer, "service_a", patch=[{"op": "replace_raw", "old": "{", "new": "\ufeff{"}]),
         "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]}, regression="XD-049")
    add("negative", cl_sig, q_read_all, "offer.verify",
        {"record": presign_record(v2_base | {"extra": json.loads(nest_arrays(63, empty=True))}, "service_a"),
         "trust": trust_std},
        {"status": "refused", "class": ["UNSUPPORTED"]}, regression="XD-049")
    add("negative", cl_sig, q_read_all, "offer.verify",
        {"record": presign_record(v2_base | {"extra": json.loads(nest_arrays(64, empty=True))}, "service_a"),
         "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]}, regression="XD-049")

    # --- AMB-051: Which profile value names a version (offer.verify) ---
    q_prof_ver = "The `profile` value that names a version is `WWAP-SERVICE/` followed by one or more groups of the digits 0 to 9, with a single dot between two groups. Every other value names no version of this profile. Two values name the same version only when all their characters are equal, so `WWAP-SERVICE/00.1` is not this version."
    cl_upd = "PROFILE.md section 2, Updates and withdrawal"
    for ver in ("WWAP-SERVICE/2", "WWAP-SERVICE/00.1", "WWAP-SERVICE/0.1.0"):
        body_v = v2_base | {"profile": ver}
        # Authentic other version -> step 4 UNSUPPORTED
        add("negative", cl_upd, q_prof_ver, "offer.verify",
            {"record": presign_record(body_v, "service_a"), "trust": trust_std},
            {"status": "refused", "class": ["UNSUPPORTED"]}, regression=None)
        # Broken signature on another version -> step 3 UNAUTHENTIC (proves it was recognized as a version)
        add("negative", cl_upd, q_prof_ver, "offer.verify",
            {"record": jcs_serialize(body_v | broken_sig), "trust": trust_std},
            {"status": "refused", "class": ["UNAUTHENTIC"]}, regression=None)
    for non_ver in ("WWAP-SERVICE/0.2-draft", "WWAP-SERVICE/.1", "WWAP-SERVICE/1.", "WWAP-SERVICE/1..2", "wwap-service/0.1"):
        body_nv = v2_base | {"profile": non_ver}
        # Names no version -> step 2 UNSUPPORTED even with a broken signature
        add("negative", cl_upd, q_prof_ver, "offer.verify",
            {"record": jcs_serialize(body_nv | broken_sig), "trust": trust_std},
            {"status": "refused", "class": ["UNSUPPORTED"]}, regression=None)
    # Empty profile -> step 1 MALFORMED
    add("negative", cl_ref, q_kept, "offer.verify",
        {"record": jcs_serialize(v2_base | {"profile": ""} | broken_sig), "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]}, regression=None)
    # Another profile without the kept members -> step 1 MALFORMED ("This comes first, also when profile names something else.")
    add("negative", cl_ref, q_kept, "offer.verify",
        {"record": jcs_serialize({"profile": "WWAP-OTHER/0.1", "other": 1} | broken_sig), "trust": trust_std},
        {"status": "refused", "class": ["MALFORMED"]}, regression=None)
    # Another profile with kept members, without 0.1-only offer members -> step 2 UNSUPPORTED
    add("negative", cl_ref, "`UNSUPPORTED`: its `profile` value names no version of this profile, so its signing input is unknown.", "offer.verify",
        {"record": jcs_serialize(v2_base | {"profile": "WWAP-OTHER/0.1", "other": 1} | broken_sig), "trust": trust_std},
        {"status": "refused", "class": ["UNSUPPORTED"]}, regression=None)

    # --- Untagged: capabilities member in trust ---
    q_trust_cap = "An entry can have a further member `capabilities`, a list of the capabilities that the key may sign for. Without it the key may sign for all. An issuer without an entry, another role, another audience, another capability or another key is `UNAUTHENTIC`."
    add("positive", cl_if, q_trust_cap, "offer.verify",
        {"record": sign_ref(std_offer, "service_a"),
         "trust": [{"issuer": "demo:service", "public_key": PUB_SERVICE_A, "roles": ["service"],
                    "audiences": ["demo"], "capabilities": ["temporal-standing.examine"]}]},
        {"status": "ok", "value": {"kind": "offer", "body": {"issuer": "demo:service"}}})
    add("positive", cl_if, q_trust_cap, "offer.verify",
        {"record": sign_ref(std_offer, "service_a"),
         "trust": [{"issuer": "demo:service", "public_key": PUB_SERVICE_A, "roles": ["service"],
                    "audiences": ["demo"], "capabilities": ["other.cap", "temporal-standing.examine"]}]},
        {"status": "ok", "value": {"kind": "offer", "body": {"issuer": "demo:service"}}})
    add("negative", cl_if, q_trust_cap, "offer.verify",
        {"record": sign_ref(std_offer, "service_a"),
         "trust": [{"issuer": "demo:service", "public_key": PUB_SERVICE_A, "roles": ["service"],
                    "audiences": ["demo"], "capabilities": ["other.cap"]}]},
        {"status": "refused", "class": ["UNAUTHENTIC"]})
    add("negative", cl_if, q_trust_cap, "offer.verify",
        {"record": sign_ref(std_offer, "service_a"),
         "trust": [{"issuer": "demo:service", "public_key": PUB_SERVICE_A, "roles": ["service"],
                    "audiences": ["demo"], "capabilities": []}]},
        {"status": "refused", "class": ["UNAUTHENTIC"]})
    add("positive", cl_if, q_trust_cap, "offer.verify",
        {"record": sign_ref(std_wd, "service_a"),
         "trust": [{"issuer": "demo:service", "public_key": PUB_SERVICE_A, "roles": ["service"],
                    "audiences": ["demo"], "capabilities": ["temporal-standing.examine"]}]},
        {"status": "ok", "value": {"kind": "withdrawal", "body": {"sequence": 2, "withdrawn": True}}})
    add("negative", cl_if, q_trust_cap, "offer.verify",
        {"record": sign_ref(std_wd, "service_a"),
         "trust": [{"issuer": "demo:service", "public_key": PUB_SERVICE_A, "roles": ["service"],
                    "audiences": ["demo"], "capabilities": ["other.cap"]}]},
        {"status": "refused", "class": ["UNAUTHENTIC"]})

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

    def add(kind, clause, quote, steps, query, now=NOW, trust=None, expect=None,
            open_text=None, allow=None, op="directory.run", regression=None):
        nonlocal n
        n += 1
        inp = {"now": now, "trust": TRUST if trust is None else trust, "steps": steps}
        if op == "directory.run":
            inp["query"] = query
        c.append(case(f"DIR-{n:03d}", kind, clause, quote, op, inp, expect, open_text, allow, regression))

    cl_s1 = "PROFILE.md section 1"
    cl_exp = "PROFILE.md section 2, Fields (Expires)"
    cl_seq = "PROFILE.md section 2, Fields (Sequence)"
    cl_aud = "PROFILE.md section 2, Fields (Issuer, audience, capability and role)"
    cl_upd = "PROFILE.md section 2, Updates and withdrawal"
    cl_s3_1 = "PROFILE.md section 3, step 1"
    cl_s3_3 = "PROFILE.md section 3, step 3"
    cl_s3_4 = "PROFILE.md section 3, step 4"
    cl_s3_5 = "PROFILE.md section 3, step 5"
    cl_s3_6 = "PROFILE.md section 3, step 6"
    cl_if = "INTERFACE.md, directory.run"

    q_intact = "A record is intact when its canonical form and its signature are unchanged. White space, member order and escapes can change on the way and carry no meaning."
    q_exp = "Unix seconds, exclusive. The offer is usable while the reader's clock is below this value."
    q_seq_rot = "At least 1. The next record for the same (issuer, role, capability, audience) has any higher number. A change of key does not restart it."
    q_unauth = "It has to be readable and authentic. Otherwise nothing changes. An unauthentic record never suppresses anything."
    q_stale = "A lower sequence than the held one is stale. Nothing changes."
    q_same = "The same sequence and the same canonical body is the same record. Several valid signatures over it count once."
    q_conflict = "The same sequence and another body is a conflict. None of these bodies is usable until an authentic higher sequence arrives."
    q_higher = "A higher sequence replaces what is held, also when the new record is a withdrawal, has expired, is refused by a rule above, belongs to a later version of this profile or is not wanted by the local policy. A record that this profile cannot use offers nothing and still suppresses its predecessor."
    q_unsup_guard = "When one of those is missing or malformed, the record is refused and changes nothing."
    q_restart = "Keep the latest sequence, its record and any conflict through a restart."
    q_wd_alone = "It is valid state even when the consumer never saw an earlier offer."
    q_join = "A paid candidate joins one rail of the service or adapter with one rail of a settlement offer for the same audience. All five identifying members agree. The settlement issuer is in the `allowed_issuers` of the service rail. If the need names acceptable settlement operators, it is among them too. Its operations contain every operation that the service rail and the need name."
    q_free = "An offer with an empty rail list is a free candidate. It satisfies a need that asks for a free service or says nothing about payment. It never satisfies a need that names an asset, a rail, an operation or a settlement operator, or that asks for a paid service."
    q_spon = "A candidate that joins two offers is sponsored when one of them is."
    q_comp = "`complete` is false when a known conflict, an authentic newer record that the program cannot use, or a gap of section 2 of the profile could hide a candidate for this query."
    q_settle_q = "With `role` `settlement` the entry stands for the offer and one of its rails, and `settler` and `settler_sequence` are `null`."
    q_uncheck = "A requirement your program cannot check makes the answer `unsupported`. In the words of the profile the result is then unresolved, with the class `UNSUPPORTED`. Never ignore it."

    svc1 = base_offer(sequence=1, expires=EXP)
    set1 = base_settlement(sequence=1, expires=EXP)
    free1 = base_offer(sequence=1, expires=EXP, rails=[])

    # --- 1. Expiry: 1 second before, at, and after (service and settler, plus clock advance) ---
    # DIR-001 (XD-001): baseline answer including complete: true.
    add("positive", cl_exp, q_exp,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(), now=EXP - 1,
        expect={"status": "ok", "value": {"candidates": [cand_paid()], "complete": True}},
        regression="XD-001")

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

    svc_long = base_offer(sequence=1, expires=EXP + 100)
    add("negative", cl_exp, q_exp,
        [{"ingest": sign_ref(svc_long, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(), now=EXP,
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_exp, q_exp,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"now": EXP}],
        base_query(), now=EXP - 1,
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # --- 2. Order of arrival ---
    svc2 = base_offer(sequence=2, release="v2", expires=EXP)
    add("positive", cl_upd, q_higher,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc2, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_paid(seq=2, release="v2")], "complete": True}})

    add("positive", cl_upd, q_stale,
        [{"ingest": sign_ref(svc2, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_paid(seq=2, release="v2")], "complete": True}})

    # --- 3. Two mirrors with same record, and repeated signatures on one body ---
    add("positive", cl_upd, q_same,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc1, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_paid()], "complete": True}})

    trust_two_keys = TRUST + [
        {"issuer": "demo:service", "public_key": PUB_OTHER_A, "roles": ["service"], "audiences": ["demo"]}
    ]
    add("positive", cl_upd, q_same,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(free1, "other_a"), "source": "mirror-b"}],
        base_query(), trust=trust_two_keys,
        expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}})

    # --- 4. Two bodies at one sequence and their correction ---
    # DIR-010 (XD-001): conflict sets complete: false.
    svc1_alt = base_offer(sequence=1, release="v1-alt", expires=EXP)
    add("unresolved", cl_upd, q_conflict,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc1_alt, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": False}},
        regression="XD-001")

    wd2 = base_withdrawal(sequence=2)
    add("unresolved", cl_upd, q_conflict,
        [{"ingest": sign_ref(svc2, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(wd2, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": False}})

    # DIR-012 (OP-11 settled): higher authentic sequence ends the conflict, complete: true.
    add("positive", cl_upd, q_conflict,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc1_alt, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(svc2, "service_a"), "source": "mirror-c"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_paid(seq=2, release="v2")], "complete": True}})

    # Conflict on sibling issuer (same capability/audience): good issuer returned, complete is false.
    svc_b1 = base_offer(issuer="demo:service-b", sequence=1, release="vb1", expires=EXP, rails=[])
    add("unresolved", cl_if, q_comp,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(base_offer(sequence=1, release="v1-alt", expires=EXP, rails=[]), "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(svc_b1, "service_b"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_free(issuer="demo:service-b", release="vb1")], "complete": False}})

    # Conflict on unrelated capability does NOT taint complete for this query.
    other_cap_a = base_offer(capability="other.cap", sequence=1, release="o1", expires=EXP, rails=[])
    other_cap_b = base_offer(capability="other.cap", sequence=1, release="o2", expires=EXP, rails=[])
    add("positive", cl_if, q_comp,
        [{"ingest": sign_ref(other_cap_a, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(other_cap_b, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}})

    # --- 5. Stale mirror after withdrawal ---
    add("negative", cl_upd, q_higher,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(wd2, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(svc1, "service_a"), "source": "mirror-c"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_upd, q_stale,
        [{"ingest": sign_ref(wd2, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # DIR-017 (OP-12 settled): higher sequence after withdrawal offers the service again, complete: true.
    svc3 = base_offer(sequence=3, release="v3", expires=EXP, rails=[])
    add("positive", cl_upd, q_higher,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(wd2, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(svc3, "service_a"), "source": "mirror-c"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_free(seq=3, release="v3")], "complete": True}})

    # --- 6. Unsupported / incompatible successor ---
    svc2_exec = base_offer(sequence=2, release="v2", effect="execute", expires=EXP, rails=[])
    add("negative", cl_upd, q_higher,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc2_exec, "service_a"), "source": "mirror-b"}],
        base_query(effect="observe"),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # DIR-019 (OP-13 settled): unsupported transport QUIC at seq 2 suppresses seq 1, complete: false.
    # Pre-signed with RFC 8032 so strict 0.1 signers do not block running this case.
    svc2_unsup = base_offer(sequence=2, release="v2", transport="QUIC", expires=EXP, rails=[])
    add("unresolved", cl_upd, q_higher,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": presign_record(svc2_unsup, "service_a"), "source": "mirror-b"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": False}})

    # --- 7. Expired successor ---
    svc2_exp = base_offer(sequence=2, release="v2", expires=NOW - 10, rails=[])
    add("negative", cl_upd, q_higher,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc2_exp, "service_a"), "source": "mirror-b"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_upd, q_higher,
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

    add("negative", cl_upd, q_restart,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(wd2, "service_a"), "source": "mirror-b"},
         {"restart": True},
         {"ingest": sign_ref(free1, "service_a"), "source": "mirror-c"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("unresolved", cl_upd, q_restart,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc1_alt, "service_a"), "source": "mirror-b"},
         {"restart": True},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": False}})

    add("negative", cl_upd, q_restart,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc2_exp, "service_a"), "source": "mirror-b"},
         {"restart": True},
         {"ingest": sign_ref(free1, "service_a"), "source": "mirror-c"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # Refused (unauthentic) record at higher sequence suppresses nothing.
    add("positive", cl_upd, q_unauth,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(base_offer(sequence=2, release="v2", expires=EXP, rails=[]), "service_b"), "source": "evil"},
         {"ingest": sign_ref(base_offer(sequence=2, release="v2", expires=EXP, rails=[]), "service_a", patch=[{"op": "flip_sig"}]), "source": "evil"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}})

    # --- 9. Settlement matching: each dimension changed on its own ---
    add("negative", cl_s3_3, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(base_settlement(rails=[base_rail(rail_id="clearing-v2", allowed_issuers=[])]), "settlement_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_s3_3, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(base_settlement(rails=[base_rail(asset_id="KNC-OTHER", allowed_issuers=[])]), "settlement_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    svc_usd6 = base_offer(rails=[base_rail(asset_id="fiat:USD", exponent=6)])
    set_usd2 = base_settlement(rails=[base_rail(asset_id="fiat:USD", exponent=2, allowed_issuers=[])])
    add("negative", cl_s3_3, q_join,
        [{"ingest": sign_ref(svc_usd6, "service_a"), "source": "m"},
         {"ingest": sign_ref(set_usd2, "settlement_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_s3_3, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(base_settlement(rails=[base_rail(proof_policy="book-v2", allowed_issuers=[])]), "settlement_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_s3_3, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(base_settlement(rails=[base_rail(finality="provisional", allowed_issuers=[])]), "settlement_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_s3_3, q_join,
        [{"ingest": sign_ref(base_offer(rails=[base_rail(allowed_issuers=["demo:settlement-b"])]), "service_a"), "source": "m"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_s3_3, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "m"}],
        base_query(settlers=["demo:settlement-b"]),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    svc_both_set = base_offer(rails=[base_rail(allowed_issuers=["demo:settlement", "demo:settlement-b"])])
    set_b1 = base_settlement(issuer="demo:settlement-b", sequence=1, release="sb1", expires=EXP)
    add("positive", cl_s3_3, q_join,
        [{"ingest": sign_ref(svc_both_set, "service_a"), "source": "m"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "m"},
         {"ingest": sign_ref(set_b1, "other_a"), "source": "m"}],
        base_query(settlers=["demo:settlement-b"]),
        expect={"status": "ok", "value": {"candidates": [cand_paid(settler="demo:settlement-b")], "complete": True}})

    add("negative", cl_s3_3, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(base_settlement(rails=[base_rail(operations=["reserve", "status", "reconcile"], allowed_issuers=[])]), "settlement_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_s3_3, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "m"}],
        base_query(operations=["status", "reconcile", "void"]),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    set_super = base_settlement(rails=[base_rail(operations=["reserve", "status", "reconcile", "refund", "void"], allowed_issuers=[])])
    add("positive", cl_s3_3, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(set_super, "settlement_a"), "source": "m"}],
        base_query(operations=["void"]),
        expect={"status": "ok", "value": {"candidates": [cand_paid()], "complete": True}})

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

    trust_other_aud = TRUST + [
        {"issuer": "demo:settlement", "public_key": PUB_SETTLE_A, "roles": ["settlement"], "audiences": ["other-aud"]}
    ]
    add("negative", cl_aud,
        "A distributor explicitly authorized for one audience cannot reuse the offer in another.",
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(base_settlement(audience="other-aud"), "settlement_a"), "source": "m"}],
        base_query(), trust=trust_other_aud,
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # --- 10. Free offers against paid queries and paid offers against free queries ---
    add("positive", cl_s3_4, q_free,
        [{"ingest": sign_ref(free1, "service_a"), "source": "m"}],
        base_query(paid="free"),
        expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}})

    add("positive", cl_s3_4, q_free,
        [{"ingest": sign_ref(free1, "service_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}})

    add("negative", cl_s3_4, q_free,
        [{"ingest": sign_ref(free1, "service_a"), "source": "m"}],
        base_query(paid="paid"),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_s3_4, q_free,
        [{"ingest": sign_ref(free1, "service_a"), "source": "m"}],
        base_query(asset_id="KNC-GENESIS"),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_s3_4, q_free,
        [{"ingest": sign_ref(free1, "service_a"), "source": "m"}],
        base_query(rail_id="clearing"),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_s3_4, q_free,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "m"}],
        base_query(paid="free"),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_s3_3, q_join,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # --- 11. Sponsorship ---
    spon_free = base_offer(sponsored=True, rails=[])
    add("negative", cl_if, "`include_sponsored` (default false)",
        [{"ingest": sign_ref(spon_free, "service_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_if, "`include_sponsored` (default false)",
        [{"ingest": sign_ref(spon_free, "service_a"), "source": "m"}],
        base_query(include_sponsored=False),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("positive", cl_if, "`sponsored` is true when one of the joined offers is sponsored.",
        [{"ingest": sign_ref(spon_free, "service_a"), "source": "m"}],
        base_query(include_sponsored=True),
        expect={"status": "ok", "value": {"candidates": [cand_free(sponsored=True)], "complete": True}})

    # DIR-050 (OP-14 settled): pair is sponsored when settler is sponsored; omitted by default, complete: true.
    set_spon = base_settlement(sponsored=True)
    add("negative", cl_s3_6, q_spon,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(set_spon, "settlement_a"), "source": "m"}],
        base_query(include_sponsored=False),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # --- 12. Query members naming something absent + positive filters + unknown query requirement ---
    pair_steps = [
        {"ingest": sign_ref(svc1, "service_a"), "source": "m"},
        {"ingest": sign_ref(set1, "settlement_a"), "source": "m"},
    ]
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
    add("positive", cl_s3_5, "Match adapters separately, with the role `adapter`.",
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(adap1, "service_a"), "source": "m"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "m"}],
        base_query(role="adapter"),
        expect={"status": "ok", "value": {"candidates": [cand_paid()], "complete": True}})

    # DIR-064 (OP-15 settled): direct query for role settlement returns one entry per rail with settler=null.
    add("positive", cl_if, q_settle_q,
        [{"ingest": sign_ref(set1, "settlement_a"), "source": "m"}],
        {"role": "settlement", "capability": "settlement.clearing", "audience": "demo"},
        expect={"status": "ok", "value": {"candidates": [cand_paid(issuer="demo:settlement", release="s1", settler=None, sseq=None)], "complete": True}})

    # Unknown query requirement MUST answer unsupported.
    add("negative", cl_if, q_uncheck,
        pair_steps, base_query(jurisdiction="eu-only"),
        expect={"status": "unsupported"})

    # --- 13. Direct directory.export smoke case ---
    add("positive", "CORE-105.md IIC-07", "A profile that keeps state MUST define what has to be handed over.",
        [{"ingest": sign_ref(free1, "service_a"), "source": "m"},
         {"ingest": sign_ref(wd2, "service_a"), "source": "m"}],
        None, op="directory.export",
        expect={"status": "ok", "value": {"records": {"$type": "list_of_nonempty_str", "min_items": 1}}})

    # --- 14. New cases for settled points, corrected rules and regressions (DIR-067..DIR-088) ---
    # DIR-067 (OP-14 second case): unsponsored service + sponsored settler with include_sponsored: true.
    add("positive", cl_s3_6, q_spon,
        [{"ingest": sign_ref(svc1, "service_a"), "source": "m"},
         {"ingest": sign_ref(set_spon, "settlement_a"), "source": "m"}],
        base_query(include_sponsored=True),
        expect={"status": "ok", "value": {"candidates": [cand_paid(sponsored=True)], "complete": True}})

    # DIR-068..DIR-069: sponsored service + unsponsored settler (default omitted vs include_sponsored: true).
    svc1_spon = base_offer(sponsored=True)
    add("negative", cl_s3_6, q_spon,
        [{"ingest": sign_ref(svc1_spon, "service_a"), "source": "m"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "m"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})
    add("positive", cl_s3_6, q_spon,
        [{"ingest": sign_ref(svc1_spon, "service_a"), "source": "m"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "m"}],
        base_query(include_sponsored=True),
        expect={"status": "ok", "value": {"candidates": [cand_paid(sponsored=True)], "complete": True}})

    # DIR-070..DIR-071 (XD-004): signed WWAP-SERVICE/0.2 at higher sequence suppresses seq 1 (both arrival orders).
    svc2_v02 = {
        "profile": "WWAP-SERVICE/0.2",
        "issuer": "demo:service",
        "role": "service",
        "capability": "temporal-standing.examine",
        "audience": "demo",
        "sequence": 2,
        "expires": EXP,
        "future_field": "v02-only",
    }
    rec_v02 = presign_record(svc2_v02, "service_a")
    add("unresolved", cl_upd, q_higher,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": rec_v02, "source": "mirror-b"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": False}},
        regression="XD-004")

    add("unresolved", cl_upd, q_higher,
        [{"ingest": rec_v02, "source": "mirror-b"},
         {"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": False}},
        regression="XD-004")

    # DIR-072: unauthentic or malformed WWAP-SERVICE/0.2 (bad sig / missing sequence) suppresses nothing.
    bad_v02_sig = json.loads(rec_v02)
    bad_v02_sig["signature"] = ("1" if bad_v02_sig["signature"][0] == "0" else "0") + bad_v02_sig["signature"][1:]
    bad_v02_noseq = dict(svc2_v02)
    del bad_v02_noseq["sequence"]
    rec_v02_noseq = presign_record(bad_v02_noseq, "service_a")
    add("positive", cl_upd, q_unsup_guard,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": jcs_serialize(bad_v02_sig), "source": "evil"},
         {"ingest": rec_v02_noseq, "source": "evil"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}})

    # DIR-073: unauthentic withdrawal at seq 2 suppresses nothing.
    add("positive", cl_upd, q_unauth,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(wd2, "service_b"), "source": "evil"},
         {"ingest": sign_ref(wd2, "service_a", patch=[{"op": "flip_sig"}]), "source": "evil"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}})

    # DIR-074 (XD-002): reformatted record accepted and same canonical body with different serialization counts once.
    add("positive", cl_s1, q_intact,
        [{"ingest": sign_ref(free1, "service_a", patch=[{"op": "reformat"}]), "source": "mirror-a"},
         {"ingest": sign_ref(free1, "service_a"), "source": "mirror-b"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}},
        regression="XD-002")

    # DIR-075: conflict in another audience does NOT make audience "demo" incomplete.
    trust_two_aud = TRUST + [
        {"issuer": "demo:service", "public_key": PUB_SERVICE_A, "roles": ["service"], "audiences": ["other-aud"]}
    ]
    other_aud_a = base_offer(audience="other-aud", sequence=1, release="a1", expires=EXP, rails=[])
    other_aud_b = base_offer(audience="other-aud", sequence=1, release="a2", expires=EXP, rails=[])
    add("positive", cl_if, q_comp,
        [{"ingest": sign_ref(other_aud_a, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(other_aud_b, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"}],
        base_query(), trust=trust_two_aud,
        expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}})

    # DIR-076: conflict in another role (adapter) does NOT make role "service" incomplete.
    adap_a = base_offer(role="adapter", sequence=1, release="a1", expires=EXP, rails=[])
    adap_b = base_offer(role="adapter", sequence=1, release="a2", expires=EXP, rails=[])
    add("positive", cl_if, q_comp,
        [{"ingest": sign_ref(adap_a, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(adap_b, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}})

    # DIR-077..DIR-078: free offer never satisfies a need naming operations or settlers.
    add("negative", cl_s3_4, q_free,
        [{"ingest": sign_ref(free1, "service_a"), "source": "m"}],
        base_query(operations=["status"]),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    add("negative", cl_s3_4, q_free,
        [{"ingest": sign_ref(free1, "service_a"), "source": "m"}],
        base_query(settlers=["demo:settlement"]),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # DIR-079..DIR-080: free adapter matches adapter query without payment requirement, fails paid query.
    free_adap = base_offer(role="adapter", sequence=1, expires=EXP, rails=[])
    add("positive", cl_s3_4, q_free,
        [{"ingest": sign_ref(free_adap, "service_a"), "source": "m"}],
        base_query(role="adapter"),
        expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}})
    add("negative", cl_s3_4, q_free,
        [{"ingest": sign_ref(free_adap, "service_a"), "source": "m"}],
        base_query(role="adapter", paid="paid"),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # DIR-081: terms and proof as hard requirements (digest labels, selecting one of two services).
    d_t1 = "sha256:" + ("1" * 64)
    d_p1 = "sha256:" + ("2" * 64)
    d_t2 = "sha256:" + ("3" * 64)
    d_p2 = "sha256:" + ("4" * 64)
    svc_tp1 = base_offer(issuer="demo:service", terms=d_t1, proof=d_p1, rails=[])
    svc_tp2 = base_offer(issuer="demo:service-b", terms=d_t2, proof=d_p2, rails=[])
    add("positive", cl_s3_6, "Apply every hard requirement before ranking and before truncation.",
        [{"ingest": sign_ref(svc_tp1, "service_a"), "source": "m"},
         {"ingest": sign_ref(svc_tp2, "service_b"), "source": "m"}],
        base_query(terms=d_t1, proof=d_p1),
        expect={"status": "ok", "value": {"candidates": [cand_free(issuer="demo:service")], "complete": True}})

    # DIR-082: order of arrival invariance for conflict resolution (seq 2 arrives before seq 1a/1b).
    add("positive", cl_upd, q_stale,
        [{"ingest": sign_ref(svc2, "service_a"), "source": "mirror-c"},
         {"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc1_alt, "service_a"), "source": "mirror-b"},
         {"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_paid(seq=2, release="v2")], "complete": True}})

    # DIR-083: key rotation does not restart sequence.
    free2 = base_offer(sequence=2, release="v2", expires=EXP, rails=[])
    add("positive", cl_seq, q_seq_rot,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(free2, "other_a"), "source": "mirror-b"},
         {"ingest": sign_ref(free1, "service_a"), "source": "mirror-c"}],
        base_query(), trust=trust_two_keys,
        expect={"status": "ok", "value": {"candidates": [cand_free(seq=2, release="v2")], "complete": True}})

    # DIR-084: standalone withdrawal at seq 1 without any earlier offer.
    wd1 = base_withdrawal(sequence=1)
    add("positive", cl_upd, q_wd_alone,
        [{"ingest": sign_ref(wd1, "service_a"), "source": "mirror-a"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": True}})

    # DIR-085: direct role settlement query on a settlement offer with two rails returns two entries.
    rail_knc = base_rail(rail_id="clearing", asset_id="KNC-GENESIS", exponent=6, proof_policy="book-v1", finality="booked", allowed_issuers=[])
    rail_usd = base_rail(rail_id="x402", asset_id="fiat:USD", exponent=2, proof_policy="receipt-v1", finality="final", allowed_issuers=[])
    set_two = base_settlement(rails=[rail_knc, rail_usd])
    add("positive", cl_if, q_settle_q,
        [{"ingest": sign_ref(set_two, "settlement_a"), "source": "m"}],
        {"role": "settlement", "capability": "settlement.clearing", "audience": "demo"},
        expect={"status": "ok", "value": {"candidates": [
            cand_paid(issuer="demo:settlement", release="s1", settler=None, sseq=None,
                      rail={"rail_id": "clearing", "asset_id": "KNC-GENESIS", "exponent": 6, "proof_policy": "book-v1", "finality": "booked"}),
            cand_paid(issuer="demo:settlement", release="s1", settler=None, sseq=None,
                      rail={"rail_id": "x402", "asset_id": "fiat:USD", "exponent": 2, "proof_policy": "receipt-v1", "finality": "final"}),
        ], "complete": True}})

    # DIR-086: uncheckable scope requirement from PROFILE.md section 3 step 1.
    add("negative", cl_s3_1,
        "A requirement that the reader cannot check, for example a scope, which is no field of an offer, makes the result unresolved. It MUST NOT be dropped silently.",
        pair_steps, base_query(scope="internal"),
        expect={"status": "unsupported"})

    # DIR-087: directory.export preserves conflict state.
    add("positive", "PROFILE.md section 2, Handing over to another implementation",
        "It consists of the held signed records: for each key the latest record with every signature that the reader kept, also one that is no longer accepted, or the conflicting records.",
        [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"},
         {"ingest": sign_ref(svc1_alt, "service_a"), "source": "mirror-b"}],
        None, op="directory.export",
        expect={"status": "ok", "value": {"records": {"$type": "list_of_nonempty_str", "min_items": 2}}})

    # DIR-088 (XD-004): WWAP-SERVICE/0.2 suppression survives restart and blocks stale seq 1 replay.
    add("unresolved", cl_upd, q_restart,
        [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
         {"ingest": rec_v02, "source": "mirror-b"},
         {"restart": True},
         {"ingest": sign_ref(free1, "service_a"), "source": "mirror-c"}],
        base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": False}},
        regression="XD-004")


    # --- Cases from generated inputs: which settlement record can hide a candidate (XD-015). ---
    q_hide = "A settlement record can hide a candidate for a service or an adapter only when a usable offer meets the need and one of its rails fits the need and allows the settlement issuer."
    set1_other = base_settlement(sequence=1, expires=EXP, terms="terms-other")
    split = [{"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"},
             {"ingest": sign_ref(set1_other, "settlement_a"), "source": "mirror-b"}]
    paid_step = [{"ingest": sign_ref(svc1, "service_a"), "source": "mirror-a"}]

    def hidden(steps, query, complete, candidates=()):
        add("unresolved", cl_s3_6, q_hide, steps, query,
            expect={"status": "ok", "value": {"candidates": list(candidates), "complete": complete}}, regression="XD-015")

    hidden(split, base_query(), True)
    hidden(split + paid_step, base_query(), False)
    hidden(split + paid_step, base_query(asset_id="EUR"), True)
    hidden(split + paid_step, base_query(terms="terms-nobody-offers"), True)
    hidden(split + paid_step, base_query(paid="free"), True)
    hidden(split + [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"}], base_query(), True, [cand_free()])
    sponsored = base_offer(sequence=1, expires=EXP, sponsored=True)
    hidden(split + [{"ingest": sign_ref(sponsored, "service_a"), "source": "mirror-a"}], base_query(), True)
    hidden(split + [{"ingest": sign_ref(sponsored, "service_a"), "source": "mirror-a"}], base_query(include_sponsored=True), False)
    hidden(split, base_query(role="settlement", capability=set1["capability"]), False)

    # `now` is the time that the reader uses. A program does not replace it by an earlier observation (XD-024).
    add("positive", cl_if, "`now` is the time that the reader uses, after it has applied the rule for an uncertain clock.",
        [{"now": EXP - 10}, {"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"}, {"now": EXP - 500}],
        base_query(), expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}}, regression="XD-024")

    # Whom a query accepts (XD-026).
    q_nobody = "An empty list of these accepts nobody."
    q_itself = "With the role `settlement`, `settlers` applies to the issuer of the offer itself."
    both = paid_step + [{"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}]
    only_settlement = base_query(role="settlement", capability=set1["capability"])

    def accepts(kind, quote, steps, query, complete, candidates=()):
        add(kind, cl_if, quote, steps, query,
            expect={"status": "ok", "value": {"candidates": list(candidates), "complete": complete}}, regression="XD-026")

    accepts("negative", q_nobody, [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"}], base_query(issuers=[]), True)
    accepts("negative", q_nobody, both, base_query(settlers=[]), True)
    accepts("negative", q_nobody, both, {**only_settlement, "settlers": []}, True)
    accepts("unresolved", q_itself, split, {**only_settlement, "settlers": ["demo:settlement-b"]}, True)
    accepts("unresolved", q_itself, split, {**only_settlement, "settlers": [set1["issuer"]]}, False)

    # A record above the size limit still takes part in the order of arrival (XD-028).
    q_above = "an authentic record above the limit still takes part in the order of arrival below."
    big = dict(make_sized_offer(131073), issuer=free1["issuer"], role=free1["role"], capability=free1["capability"],
               audience=free1["audience"], sequence=2)
    assert len(jcs_serialize(big).encode()) > 131072
    first = {"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"}
    add("negative", cl_upd, q_above, [first, {"ingest": presign_record(big, "service_a"), "source": "mirror-a"}], base_query(),
        expect={"status": "ok", "value": {"candidates": [], "complete": False}}, regression="XD-028")
    add("positive", cl_upd, q_above, [first, {"ingest": presign_record(big, "service_b"), "source": "mirror-a"}], base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_free()], "complete": True}}, regression="XD-028")

    # Two settlement offers of one settler are two candidates.
    set1_second = base_settlement(sequence=1, expires=EXP, capability="settlement.second")
    add("positive", cl_if, "Two settlement offers of one settler can give two entries that look the same here. Both are listed.",
        both + [{"ingest": sign_ref(set1_second, "settlement_a"), "source": "mirror-a"}], base_query(),
        expect={"status": "ok", "value": {"candidates": [cand_paid(), cand_paid()], "complete": True}})

    # A conflict of an issuer that the need does not accept hides nothing.
    q_could = "makes an answer incomplete when it could hide a candidate."
    for issuers, complete in ([], True), (["demo:settlement-b"], True), ([set1["issuer"]], False):
        add("unresolved", cl_s3_6, q_could, split, {**only_settlement, "issuers": issuers},
            expect={"status": "ok", "value": {"candidates": [], "complete": complete}}, regression="XD-026")

    def answer(tag, quote, steps, query, complete, *candidates, kind="unresolved", clause=cl_s3_6, trust=None):
        add(kind, clause, quote, steps, query, trust=trust,
            expect={"status": "ok", "value": {"candidates": list(candidates), "complete": complete}}, regression=tag)

    # The settlement offer has to support what the need names. The service rail need not (XD-032).
    q_ops = "Its operations contain every operation that the service rail and the need name."
    few = base_offer(sequence=1, expires=EXP, rails=[base_rail(operations=["status", "reconcile"])])
    few_step = [{"ingest": sign_ref(few, "service_a"), "source": "mirror-a"}]
    set1_step = [{"ingest": sign_ref(set1, "settlement_a"), "source": "mirror-a"}]
    answer("XD-032", q_ops, few_step + split, base_query(operations=["refund"]), False, clause=cl_s3_3)
    answer("XD-032", q_ops, few_step + set1_step, base_query(operations=["refund"]), True, cand_paid(), clause=cl_s3_3, kind="positive")
    other_rail = [{"ingest": sign_ref(base_offer(sequence=1, expires=EXP, rails=[
        base_rail(operations=["status", "reconcile"], allowed_issuers=["demo:settlement-b"])]), "service_a"), "source": "mirror-a"}]
    answer("XD-032", q_hide, other_rail + split, base_query(operations=["refund"]), True)

    # Nothing hides an offer from a need that none can meet (XD-033).
    q_none = "Nothing can hide a candidate from a need that no offer can meet, so the empty answer to it is complete."
    contested = [{"ingest": sign_ref(base_offer(sequence=1, expires=EXP, release=r, rails=[]), "service_a"), "source": s}
                 for r, s in (("v1", "mirror-a"), ("v2", "mirror-b"))]
    answer("XD-033", q_none, split, {**only_settlement, "paid": "free"}, True)
    answer("XD-033", q_none, split, {**only_settlement, "paid": "paid"}, False)
    for impossible in ({"settlers": []}, {"issuers": []}, {"paid": "free", "asset_id": "KNC-GENESIS"},
                       {"paid": "free", "rail_id": "clearing"}, {"paid": "free", "operations": ["refund"]},
                       {"paid": "free", "settlers": ["demo:settlement"]}):
        answer("XD-033", q_none, contested, base_query(**impossible), True)
    answer("XD-033", q_none, contested, base_query(paid="free"), False)
    answer("XD-033", q_none, contested, base_query(paid="free", operations=[]), False)

    # What a predecessor dropped concerns one key (XD-034).
    q_drop = "| A dropped signature | Those that need its key, while no kept signature is accepted | A higher sequence, or reading the sources again |"
    q_end = "A higher sequence, or reading the sources again"
    nine = nine_keys()
    witnessed = base_offer(issuer="demo:witnessed", sequence=1, expires=EXP, rails=[])
    ninefold = [{"ingest": jcs_serialize(witnessed | {"signature": ed25519_sign(seed, signing_input_bytes(witnessed))[1]}),
                 "source": "mirror-a"} for seed, _ in nine]
    newer = witnessed | {"sequence": 2}
    newer_step = {"ingest": jcs_serialize(newer | {"signature": ed25519_sign(nine[8][0], signing_input_bytes(newer))[1]}),
                  "source": "mirror-a"}
    many = TRUST + [{"issuer": "demo:witnessed", "public_key": public, "roles": ["service"], "audiences": ["demo"]}
                    for _, public in nine]
    free_step = [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"}]
    restart = [{"restart": True}]
    own, other = base_query(issuers=["demo:witnessed"]), base_query(issuers=["demo:service"])
    held = cand_free(issuer="demo:witnessed")
    answer("XD-034", q_drop, free_step + ninefold + restart, other, True, cand_free(), kind="positive", clause=cl_upd, trust=many)
    answer("XD-034", q_drop, ninefold + restart, own, True, held, kind="positive", clause=cl_upd, trust=many)
    answer("XD-034", q_drop, ninefold, own, True, held, kind="positive", clause=cl_upd, trust=many)
    answer("XD-034", q_end, ninefold + restart + [newer_step], own, True, held | {"sequence": 2}, kind="positive", clause=cl_upd, trust=many)
    answer("XD-034", q_end, ninefold + [newer_step] + restart, base_query(), True, held | {"sequence": 2}, kind="positive", clause=cl_upd, trust=many)

    # What a contested record says does not count (XD-039).
    q_says = "What a contested or unusable record itself says does not count here, since nobody knows what its issuer offers now."
    euro = base_rail(asset_id="EUR", exponent=2, rail_id="sepa", allowed_issuers=[])
    elsewhere = [{"ingest": sign_ref(base_settlement(sequence=1, expires=EXP, release=r, rails=[euro]), "settlement_a"), "source": s}
                 for r, s in (("s1", "mirror-a"), ("s2", "mirror-b"))]
    answer("XD-039", q_says, paid_step + elsewhere, base_query(), False)
    answer("XD-039", q_says, paid_step + elsewhere, base_query(asset_id="EUR"), True)
    answer("XD-039", q_says, contested, base_query(release="v3"), False)
    answer("XD-039", q_says, contested, base_query(terms="other-terms"), False)

    # --- XD-041: 1 MiB text limit (1048576 vs 1048577 bytes) in directory.run ---
    q_text_limit = "The text of a single record has at most 1048576 bytes as received. A longer one MUST be refused as malformed without being read, and it changes nothing. This limit holds in every version of this profile."
    cl_s2 = "PROFILE.md section 2"
    answer("XD-041", q_text_limit,
           [{"ingest": sign_ref(free1, "service_a", patch=[{"op": "pad_bytes", "bytes": 1048576}]), "source": "mirror-a"}],
           base_query(), True, cand_free(), kind="positive", clause=cl_s2)
    answer("XD-041", q_text_limit,
           [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
            {"ingest": sign_ref(free2, "service_a", patch=[{"op": "pad_bytes", "bytes": 1048577}]), "source": "mirror-b"}],
           base_query(), True, cand_free(), kind="negative", clause=cl_s2)
    answer("XD-041", q_text_limit,
           [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
            {"ingest": sign_ref(wd2, "service_a", patch=[{"op": "pad_bytes", "bytes": 1048576}]), "source": "mirror-b"}],
           base_query(), True, kind="positive", clause=cl_s2)
    answer("XD-041", q_text_limit,
           [{"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
            {"ingest": sign_ref(wd2, "service_a", patch=[{"op": "pad_bytes", "bytes": 1048577}]), "source": "mirror-b"}],
           base_query(), True, cand_free(), kind="negative", clause=cl_s2)

    # --- XD-042: Signed higher sequence with bad number does not suppress; v0.2 with null suppresses ---
    q_read_all = "A record is JSON in UTF-8. Text that is not valid UTF-8, a byte order mark at the start, an escape for one half of a surrogate pair, a duplicate member name at any depth, arrays and objects nested more than 64 deep, a number outside the rule below and trailing data MUST be refused. The outermost object is the first level. These rules for reading hold in every version of this profile. A record that breaks one of them cannot be read."
    q_v2_null = "A later version can have other members and can allow `null` in them."
    cl_can = "PROFILE.md section 2, Canonical form and signature"
    v2_base = {"profile": "WWAP-SERVICE/0.2", **{k: free1[k] for k in KEY_MEMBERS}, "sequence": 2}
    answer("XD-042", q_read_all,
           [first, {"ingest": presign_careless(base_offer(sequence=2, expires=-1, rails=[]), "service_a"), "source": "m"}],
           base_query(), True, cand_free(), kind="negative", clause=cl_can)
    answer("XD-042", q_read_all,
           [first, {"ingest": presign_careless(base_offer(sequence=2, expires=EXP, rails=[]), "service_a",
                                               raw_replace=(f'"expires":{EXP}', f'"expires":{EXP}.0')), "source": "m"}],
           base_query(), True, cand_free(), kind="negative", clause=cl_can)
    answer("XD-042", q_read_all,
           [first, {"ingest": presign_careless(v2_base | {"extra": 1.5}, "service_a"), "source": "m"}],
           base_query(), True, cand_free(), kind="negative", clause=cl_can)
    answer("XD-042", q_read_all,
           [first, {"ingest": presign_careless(v2_base | {"extra": {"nested": [1, -1]}}, "service_a"), "source": "m"}],
           base_query(), True, cand_free(), kind="negative", clause=cl_can)
    answer("XD-042", q_v2_null,
           [first, {"ingest": presign_record(v2_base | {"extra": None}, "service_a"), "source": "m"}],
           base_query(), False, kind="unresolved", clause=cl_upd)
    answer("XD-042", q_v2_null,
           [first, {"ingest": presign_record(v2_base | {"extra": {"nested": None}}, "service_a"), "source": "m"}],
           base_query(), False, kind="unresolved", clause=cl_upd)

    # --- XD-043: Withdrawal signed with key 2, key 2 retired, with and without restart, then re-signed and superseded ---
    cl_ho = "PROFILE.md section 2, Handing over to another implementation"
    q_retire = "A record without an accepted signature, for example since its key was retired, stays held. It offers nothing. Its sequence and its body still count in steps 2 to 4 above."
    q_replace_sig = "An accepted signature then takes the place of one that is no longer accepted."
    trust_svc_only_a = [
        {"issuer": "demo:service", "public_key": PUB_SERVICE_A, "roles": ["service", "adapter"], "audiences": ["demo"]},
    ]
    retire_step = {"trust": trust_svc_only_a}
    wd2_k2 = {"ingest": sign_ref(wd2, "other_a"), "source": "mirror-b"}
    wd2_k1 = {"ingest": sign_ref(wd2, "service_a"), "source": "mirror-c"}
    free3_k1 = {"ingest": sign_ref(svc3, "service_a"), "source": "mirror-c"}
    # With restart, then seq 1 arrives again -> no candidate, incomplete
    answer("XD-043", q_retire, [first, wd2_k2, retire_step, {"restart": True}, first],
           base_query(), False, kind="unresolved", clause=cl_ho, trust=trust_two_keys)
    # Without restart, then seq 1 arrives again -> no candidate. The reader still knows what the record said
    answer("XD-043", "The reader has accepted this record itself and sees that its keys are no longer accepted, so this alone makes no answer incomplete.",
           [first, wd2_k2, retire_step, first], base_query(), True, kind="negative", clause=cl_upd, trust=trust_two_keys)
    # Does not taint another key's completeness
    answer("XD-043", q_drop, [first, wd2_k2, retire_step, {"restart": True}, first],
           base_query(issuers=["demo:service-b"]), True, kind="positive", clause=cl_ho, trust=trust_two_keys)
    # Then withdrawal again with an accepted signature -> no candidate, complete
    answer("XD-043", q_replace_sig, [first, wd2_k2, retire_step, {"restart": True}, first, wd2_k1],
           base_query(), True, kind="positive", clause=cl_upd, trust=trust_two_keys)
    # And an authentic higher offer -> candidate seq 3, complete
    answer("XD-043", q_higher, [first, wd2_k2, retire_step, {"restart": True}, first, free3_k1],
           base_query(), True, cand_free(seq=3, release="v3"), kind="positive", clause=cl_ho, trust=trust_two_keys)

    # --- XD-044: Conflict whose two keys are both retired, before and after restart, then ended by higher sequence ---
    q_conf_ret = "A held conflict stays one when the keys of its records are retired later."
    q_conf_ho = "A conflict that the predecessor held stays a conflict until an authentic higher sequence arrives, also when the successor accepts only one of its records or none."
    trust_three_keys = [
        {"issuer": "demo:service", "public_key": PUB_SERVICE_A, "roles": ["service", "adapter"], "audiences": ["demo"]},
        {"issuer": "demo:service", "public_key": PUB_OTHER_A, "roles": ["service", "adapter"], "audiences": ["demo"]},
        {"issuer": "demo:service", "public_key": PUB_SERVICE_B, "roles": ["service", "adapter"], "audiences": ["demo"]},
    ]
    trust_third_only = [
        {"issuer": "demo:service", "public_key": PUB_SERVICE_B, "roles": ["service", "adapter"], "audiences": ["demo"]},
    ]
    free1_alt = base_offer(sequence=1, release="v1-alt", expires=EXP, rails=[])
    conf_two_keys = [
        {"ingest": sign_ref(free1, "service_a"), "source": "mirror-a"},
        {"ingest": sign_ref(free1_alt, "other_a"), "source": "mirror-b"},
    ]
    retire_both = {"trust": trust_third_only}
    free2_k3 = {"ingest": sign_ref(free2, "service_b"), "source": "mirror-c"}
    answer("XD-044", q_conf_ret, conf_two_keys + [retire_both],
           base_query(), False, kind="unresolved", clause=cl_upd, trust=trust_three_keys)
    answer("XD-044", q_conf_ho, conf_two_keys + [retire_both, {"restart": True}],
           base_query(), False, kind="unresolved", clause=cl_ho, trust=trust_three_keys)
    answer("XD-044", q_conf_ho, conf_two_keys + [retire_both, {"restart": True}, free2_k3],
           base_query(), True, cand_free(seq=2, release="v2"), kind="positive", clause=cl_ho, trust=trust_three_keys)
    answer("XD-044", q_conf_ret, conf_two_keys + [retire_both, free2_k3],
           base_query(), True, cand_free(seq=2, release="v2"), kind="positive", clause=cl_upd, trust=trust_three_keys)

    # --- XD-048: Needs validation and closed list of unmeetable needs beside a conflict ---
    q_need_rule = "Each value by itself follows the rule for its member in section 2. Whether an offer can have two of them together is no question of the form. Each of its lists holds distinct identifiers, at most 32. An empty list of operations asks for nothing. A need that breaks such a rule is malformed, whatever else it asks for."
    q_closed_list = "Such needs are exactly these: a settlement service for free, a free service or adapter together with an asset, a rail, another identifying member of a rail, an operation or a settlement operator, and an empty list of acceptable issuers or settlement operators. For every other need the reader assumes that an offer could meet it."
    ops32_q = ["status", "reconcile"] + [f"op-{i}" for i in range(30)]
    ops33_q = ["status", "reconcile"] + [f"op-{i}" for i in range(31)]
    iss32_q = ["demo:service"] + [f"demo:svc-{i}" for i in range(31)]
    iss33_q = ["demo:service"] + [f"demo:svc-{i}" for i in range(32)]
    set32_q = ["demo:settlement"] + [f"demo:set-{i}" for i in range(31)]
    set33_q = ["demo:settlement"] + [f"demo:set-{i}" for i in range(32)]

    # 32 vs 33 entries in operations, issuers, settlers
    answer("XD-048", q_need_rule, pair_steps, base_query(operations=ops32_q), True, kind="positive", clause=cl_s3_1)
    add("negative", cl_s3_1, q_need_rule, pair_steps, base_query(operations=ops33_q),
        expect={"status": "refused", "class": ["MALFORMED"]}, regression="XD-048")
    answer("XD-048", q_need_rule, free_step, base_query(issuers=iss32_q), True, cand_free(), kind="positive", clause=cl_s3_1)
    add("negative", cl_s3_1, q_need_rule, free_step, base_query(issuers=iss33_q),
        expect={"status": "refused", "class": ["MALFORMED"]}, regression="XD-048")
    answer("XD-048", q_need_rule, pair_steps, base_query(settlers=set32_q), True, cand_paid(), kind="positive", clause=cl_s3_1)
    add("negative", cl_s3_1, q_need_rule, pair_steps, base_query(settlers=set33_q),
        expect={"status": "refused", "class": ["MALFORMED"]}, regression="XD-048")

    # Duplicates, bad effect/role/paid/exponent, invalid identifiers
    for bad_q in (
        base_query(operations=["status", "status"]),
        base_query(issuers=["demo:service", "demo:service"]),
        base_query(settlers=["demo:settlement", "demo:settlement"]),
        base_query(effect="delete"),
        base_query(role="oracle"),
        base_query(paid="maybe"),
        base_query(exponent=19),
        base_query(exponent=-1),
        base_query(capability=""),
        base_query(audience="demo aud"),
        base_query(terms="t\u00e9rms"),
        base_query(proof="p" * 257),
        base_query(issuers=[""]),
        base_query(operations=["a b"]),
    ):
        add("negative", cl_s3_1, q_need_rule, free_step, bad_q,
            expect={"status": "refused", "class": ["MALFORMED"]}, regression="XD-048")

    # Empty list of operations asks for nothing (matches free and paid offers)
    answer("XD-048", q_need_rule, free_step, base_query(operations=[]), True, cand_free(), kind="positive", clause=cl_s3_1)
    answer("XD-048", q_need_rule, pair_steps, base_query(operations=[]), True, cand_paid(), kind="positive", clause=cl_s3_1)
    answer("XD-048", q_need_rule, free_step, base_query(paid="free", operations=[]), True, cand_free(), kind="positive", clause=cl_s3_1)

    # Closed list of unmeetable needs beside a conflict (including exponent, proof_policy, finality, adapter)
    adap_contested = [{"ingest": sign_ref(base_offer(role="adapter", sequence=1, expires=EXP, release=r, rails=[]), "service_a"), "source": s}
                      for r, s in (("a1", "mirror-a"), ("a2", "mirror-b"))]
    for impossible in (
        {"paid": "free", "exponent": 6},
        {"paid": "free", "proof_policy": "book-v1"},
        {"paid": "free", "finality": "booked"},
        {"paid": "free", "asset_id": "KNC-GENESIS"},
        {"paid": "free", "rail_id": "clearing"},
        {"paid": "free", "operations": ["refund"]},
        {"paid": "free", "settlers": ["demo:settlement"]},
        {"issuers": []},
        {"settlers": []},
    ):
        answer("XD-048", q_closed_list, contested, base_query(**impossible), True)
    for impossible_adap in (
        {"role": "adapter", "paid": "free", "exponent": 6},
        {"role": "adapter", "paid": "free", "proof_policy": "book-v1"},
        {"role": "adapter", "paid": "free", "finality": "booked"},
    ):
        answer("XD-048", q_closed_list, adap_contested, base_query(**impossible_adap), True)
    answer("XD-048", q_closed_list, split, {**only_settlement, "paid": "free"}, True)
    # Any other need beside a conflict -> reader assumes an offer could meet it -> complete: False
    answer("XD-048", q_closed_list, contested, base_query(paid="paid", exponent=6, proof_policy="book-v1", finality="booked"), False)
    answer("XD-048", q_closed_list, contested, base_query(effect="execute"), False)
    answer("XD-048", q_need_rule, contested, base_query(effect="settle"), False, clause=cl_s3_1)
    answer("XD-048", q_need_rule, contested, base_query(asset_id="KNC-GENESIS", exponent=2), False, clause=cl_s3_1)

    # --- XD-049: Nesting 64 vs 65 and BOM in directory.run ---
    answer("XD-049", q_read_all,
           [first, {"ingest": presign_record(v2_base | {"extra": json.loads(nest_arrays(63, empty=True))}, "service_a"), "source": "m"}],
           base_query(), False, kind="unresolved", clause=cl_can)
    answer("XD-049", q_read_all,
           [first, {"ingest": presign_record(v2_base | {"extra": json.loads(nest_arrays(64, empty=True))}, "service_a"), "source": "m"}],
           base_query(), True, cand_free(), kind="negative", clause=cl_can)
    answer("XD-049", q_read_all,
           [first, {"ingest": sign_ref(wd2, "service_a", patch=[{"op": "replace_raw", "old": "{", "new": "\ufeff{"}]), "source": "m"}],
           base_query(), True, cand_free(), kind="negative", clause=cl_can)

    # --- AMB-051: Which profile value names a version (as successor of a held offer) ---
    q_prof_ver = "The `profile` value that names a version is `WWAP-SERVICE/` followed by one or more groups of the digits 0 to 9, with a single dot between two groups. Every other value names no version of this profile. Two values name the same version only when all their characters are equal, so `WWAP-SERVICE/00.1` is not this version."
    for ver in ("WWAP-SERVICE/2", "WWAP-SERVICE/00.1", "WWAP-SERVICE/0.1.0"):
        answer(None, q_prof_ver,
               [first, {"ingest": presign_record(v2_base | {"profile": ver}, "service_a"), "source": "m"}],
               base_query(), False, kind="unresolved", clause=cl_upd)
    for non_ver in ("WWAP-SERVICE/0.2-draft", "WWAP-SERVICE/.1", "WWAP-SERVICE/1.", "WWAP-SERVICE/1..2", "", "wwap-service/0.1"):
        answer(None, q_prof_ver,
               [first, {"ingest": presign_record(v2_base | {"profile": non_ver}, "service_a"), "source": "m"}],
               base_query(), True, cand_free(), kind="negative", clause=cl_upd)
    answer(None, q_prof_ver,
           [first, {"ingest": presign_record({"profile": "WWAP-OTHER/0.1", "other": 1}, "service_a"), "source": "m"}],
           base_query(), True, cand_free(), kind="negative", clause=cl_upd)
    answer(None, q_prof_ver,
           [first, {"ingest": presign_record(v2_base | {"profile": "WWAP-OTHER/0.1", "other": 1}, "service_a"), "source": "m"}],
           base_query(), True, cand_free(), kind="negative", clause=cl_upd)

    # --- Untagged: capabilities in trust (directory.run) ---
    q_trust_cap = "An entry can have a further member `capabilities`, a list of the capabilities that the key may sign for. Without it the key may sign for all. An issuer without an entry, another role, another audience, another capability or another key is `UNAUTHENTIC`."
    trust_cap_split = [
        {"issuer": "demo:service", "public_key": PUB_SERVICE_A, "roles": ["service"], "audiences": ["demo"],
         "capabilities": ["temporal-standing.examine"]},
        {"issuer": "demo:service", "public_key": PUB_OTHER_A, "roles": ["service"], "audiences": ["demo"],
         "capabilities": ["other.cap"]},
    ]
    answer(None, q_trust_cap, [first, wd2_k2], base_query(), True, cand_free(),
           kind="positive", clause="INTERFACE.md, The authentication profile of the suite", trust=trust_cap_split)
    answer(None, q_trust_cap, [first], base_query(), True,
           kind="negative", clause="INTERFACE.md, The authentication profile of the suite",
           trust=[{"issuer": "demo:service", "public_key": PUB_SERVICE_A, "roles": ["service"], "audiences": ["demo"],
                   "capabilities": ["other.cap"]}])

    # --- Untagged: query options exponent, proof_policy, finality ---
    q_qopts = "`query` holds hard requirements: `role`, `capability`, `audience`, and optionally `effect`, `terms`, `proof`, `release`, `asset_id`, `rail_id`, `exponent`, `proof_policy`, `finality`, `operations`, `issuers`, `settlers`, `include_sponsored` (default false), `paid` (`free`, `paid` or absent for both)."
    rail_knc_svc = base_rail(rail_id="clearing", asset_id="KNC-GENESIS", exponent=6, proof_policy="book-v1", finality="booked")
    rail_usd_svc = base_rail(rail_id="x402", asset_id="fiat:USD", exponent=2, proof_policy="receipt-v1", finality="final")
    svc_two = base_offer(rails=[rail_knc_svc, rail_usd_svc])
    two_rail_steps = [
        {"ingest": sign_ref(svc_two, "service_a"), "source": "m"},
        {"ingest": sign_ref(set_two, "settlement_a"), "source": "m"},
    ]
    cand_knc = cand_paid(rail={"rail_id": "clearing", "asset_id": "KNC-GENESIS", "exponent": 6, "proof_policy": "book-v1", "finality": "booked"})
    cand_usd = cand_paid(rail={"rail_id": "x402", "asset_id": "fiat:USD", "exponent": 2, "proof_policy": "receipt-v1", "finality": "final"})
    answer(None, q_qopts, two_rail_steps, base_query(exponent=6), True, cand_knc, kind="positive", clause=cl_if)
    answer(None, q_qopts, two_rail_steps, base_query(exponent=2), True, cand_usd, kind="positive", clause=cl_if)
    answer(None, q_qopts, two_rail_steps, base_query(exponent=8), True, kind="negative", clause=cl_if)
    answer(None, q_qopts, two_rail_steps, base_query(proof_policy="receipt-v1"), True, cand_usd, kind="positive", clause=cl_if)
    answer(None, q_qopts, two_rail_steps, base_query(proof_policy="absent-pp"), True, kind="negative", clause=cl_if)
    answer(None, q_qopts, two_rail_steps, base_query(finality="final"), True, cand_usd, kind="positive", clause=cl_if)
    answer(None, q_qopts, two_rail_steps, base_query(finality="absent-fin"), True, kind="negative", clause=cl_if)
    # Free offer never matches exponent, proof_policy or finality
    answer(None, q_qopts, free_step, base_query(exponent=6), True, kind="negative", clause=cl_if)
    answer(None, q_qopts, free_step, base_query(proof_policy="book-v1"), True, kind="negative", clause=cl_if)
    answer(None, q_qopts, free_step, base_query(finality="booked"), True, kind="negative", clause=cl_if)
    # Direct settlement query with exponent, proof_policy, finality
    answer(None, q_qopts, [{"ingest": sign_ref(set_two, "settlement_a"), "source": "m"}],
           {**only_settlement, "exponent": 2, "proof_policy": "receipt-v1", "finality": "final"},
           True, cand_paid(issuer="demo:settlement", release="s1", settler=None, sseq=None,
                           rail={"rail_id": "x402", "asset_id": "fiat:USD", "exponent": 2, "proof_policy": "receipt-v1", "finality": "final"}),
           kind="positive", clause=cl_if)

    # --- Untagged: >8 signatures and retirement of all that a reader may have kept (two permitted outcomes) ---
    q_nine_limit = "A reader MAY limit how many it keeps, to no fewer than eight. An accepted signature then takes the place of one that is no longer accepted. Every signature that it does not keep counts as dropped, also one that lost its place. While it accepts none of those it kept, its answer is incomplete."
    trust_only_ninth = TRUST + [{"issuer": "demo:witnessed", "public_key": nine[8][1], "roles": ["service"], "audiences": ["demo"]}]
    trust_first_and_ninth = TRUST + [
        {"issuer": "demo:witnessed", "public_key": nine[0][1], "roles": ["service"], "audiences": ["demo"]},
        {"issuer": "demo:witnessed", "public_key": nine[8][1], "roles": ["service"], "audiences": ["demo"]},
    ]
    # Open case: 9 signatures ingested, then first 8 keys retired (leaving only the 9th key).
    # A reader that kept all 9 returns the candidate with complete: true; one that kept the first 8 and dropped the 9th returns [] with complete: false.
    answer(None, q_nine_limit, ninefold + [{"trust": trust_only_ninth}, ninefold[8]], own, True, held,
           kind="positive", clause=cl_upd, trust=many)
    # Retiring 7 of 9 keys leaves 2 trusted keys; keeping at least 8 of 9 guarantees at least 1 remains -> settled positive
    answer(None, q_nine_limit, ninefold + [{"trust": trust_first_and_ninth}], own, True, held,
           kind="positive", clause=cl_upd, trust=many)

    # --- XD-051: A malformed value comes before a requirement that no reader can check ---
    for wrong in ({"effect": "delete"}, {"operations": ["status", "status"]}):
        add("negative", cl_s3_1, q_need_rule, pair_steps, base_query(scope="internal", **wrong),
            expect={"status": "refused", "class": ["MALFORMED"]}, regression="XD-051")

    # --- XD-050: Every kept signature goes through a restart, also when none is accepted at that moment ---
    q_kept = "for each key the latest record with every signature that the reader kept, also one that is no longer accepted, or the conflicting records."
    for index in (0, 7):
        one_back = TRUST + [{"issuer": "demo:witnessed", "public_key": nine[index][1], "roles": ["service"], "audiences": ["demo"]}]
        # The key is accepted again, so the answer is incomplete until the sources were read again (AMB-054).
        answer("XD-050", q_kept, ninefold[:8] + [{"trust": TRUST}, {"restart": True}, {"trust": one_back}], own, False, held,
               clause=cl_ho, trust=many)

    # --- XD-052 to XD-056: complete successor state and source rereads ---
    def successor_state(records=(), refused=False, dropped=(), floors=(), unreadable=False):
        return {"records": list(records), "refused": refused, "dropped": list(dropped),
                "floors": list(floors), "unreadable": unreadable}

    def state_key(body, sequence):
        return {name: body[name] for name in ("issuer", "role", "capability", "audience")} | {"sequence": sequence}

    def handover_steps(state, *following):
        return [{"handover": state}, *following]

    def witnessed_trust(indices):
        return TRUST + [{"issuer": "demo:witnessed", "public_key": nine[index][1],
                         "roles": ["service"], "audiences": ["demo"]} for index in indices]

    q_third_row = "| An accepted signature over a record, when none was accepted at the restart or the handover | Those that need its key, while no kept signature is accepted | An authentic record of the key with this sequence or a higher one arrives, or reading the sources again |"
    q_first_row = "| A refused key, or what a signing key signed before it was accepted | All | Reading the sources again |"
    q_floor_row = "| The record of a floor | Those that need its key | An authentic record with this sequence or a higher one arrives |"
    q_unreadable_row = "| A record that came with a handover and that nobody can read | All | Nothing that arrives. It takes a new handover |"
    q_reread = "Reading the sources again means that every source was read completely after the gap arose. A record that was refused counts as read. A gap that arises during this reading stays, and when one source cannot be read, no gap ends by it."
    q_retire_process = "The reader has accepted this record itself and sees that its keys are no longer accepted, so this alone makes no answer incomplete. That holds for a record of a later version too."
    q_reaccept = "A signing key that is accepted again while nothing arrives makes the record usable. That does not end the gap of the third row, and it opens the gap of the first row, so the answers stay incomplete until the sources were read again."
    q_restart_ends = "A restart or a handover at which a kept signature is accepted ends the gap of the third row, and not that of the first."
    q_drop_row = "| A dropped signature | Those that need its key, while no kept signature is accepted | A higher sequence, or reading the sources again |"
    q_accepted_first = "When it cannot keep every signature over one body, it keeps the accepted ones first, whatever the order was."
    q_floor_form = "An entry below the sequence of the held record of its key says nothing, and an entry of `floors` with the same sequence neither. An entry of `dropped` above that sequence, or for a key without a held record, is a floor."
    q_other_issuer = "A gap that belongs to one key can last for ever when its issuer is gone. A need that names other acceptable issuers does not meet it."

    # Nine handed-over signatures keep the accepted one first, at either end of records.
    nine_records = [step["ingest"] for step in ninefold]
    for accepted_index, reordered in ((0, nine_records), (8, list(reversed(nine_records)))):
        accepted_state = successor_state(reordered)
        answer("XD-052", q_accepted_first, handover_steps(accepted_state), own, True, held,
               kind="positive", clause=cl_ho, trust=witnessed_trust([accepted_index]))
        answer("XD-052", q_drop, handover_steps(accepted_state, {"trust": TRUST}), own, False,
               clause=cl_ho, trust=witnessed_trust([accepted_index]))

    # Eight kept signatures, one retired key, and an accepted ninth that takes its place.
    without_first = witnessed_trust(range(1, 9))
    replacement = ninefold[:8] + [{"trust": without_first}, ninefold[8]]
    answer("XD-052", q_replace_sig, replacement, own, True, held,
           kind="positive", clause=cl_upd, trust=many)
    retired_after_replacement = replacement + [{"trust": TRUST}]
    answer("XD-052", q_drop, retired_after_replacement, own, False, clause=cl_upd, trust=many)
    answer("XD-052", q_drop_row, retired_after_replacement + [{"trust": witnessed_trust([0])}],
           own, False, clause=cl_ho, trust=many)
    answer("XD-052", q_end, retired_after_replacement + [{"trust": witnessed_trust([8])}, newer_step],
           own, False, held | {"sequence": 2}, clause=cl_ho, trust=many)
    answer("XD-052", q_reread, retired_after_replacement + [{"all_sources": []}],
           own, True, kind="positive", clause=cl_ho, trust=many)
    reading_nine = ninefold[:8] + [{"trust": witnessed_trust([8])}, {"all_sources": nine_records}]
    answer("XD-052", q_accepted_first, reading_nine, own, True, held,
           kind="positive", clause=cl_ho, trust=many)
    answer("XD-052", q_reread, reading_nine + [{"trust": TRUST}], own, False, clause=cl_ho, trust=many)

    # A record without an accepted signature at restart or handover.
    inactive_state = successor_state([sign_ref(free1, "other_a")])
    answer("XD-053", q_retire, [first, {"trust": []}, {"restart": True}], base_query(), False, clause=cl_ho)
    answer("XD-053", q_third_row, handover_steps(inactive_state), base_query(), False,
           clause=cl_ho, trust=trust_svc_only_a)
    accepted_again = {"ingest": sign_ref(free1, "service_a"), "source": "mirror-c"}
    newly_accepted = handover_steps(inactive_state, accepted_again, {"trust": []})
    answer("XD-053", q_third_row, newly_accepted, base_query(), True,
           kind="positive", clause=cl_ho, trust=trust_svc_only_a)
    answer("XD-053", q_reaccept, newly_accepted + [{"restart": True}, {"trust": trust_svc_only_a}],
           base_query(), False, cand_free(), clause=cl_ho, trust=trust_svc_only_a)
    answer("XD-053", q_reaccept, newly_accepted + [{"restart": True}, {"trust": trust_svc_only_a}, {"trust": []}],
           base_query(), False, clause=cl_ho, trust=trust_svc_only_a)
    answer("XD-053", q_reaccept, handover_steps(inactive_state, {"trust": trust_two_keys}),
           base_query(), False, cand_free(), clause=cl_ho, trust=trust_svc_only_a)
    answer("XD-053", q_restart_ends,
           newly_accepted + [{"restart": True}, {"trust": trust_svc_only_a}, {"restart": True}, {"trust": []}],
           base_query(), False, clause=cl_ho, trust=trust_svc_only_a)
    accepted_handover = handover_steps(successor_state([sign_ref(free1, "service_a")]), {"trust": []})
    answer("XD-053", q_retire_process, accepted_handover, base_query(), True,
           kind="positive", clause=cl_ho)
    answer("XD-053", q_third_row, accepted_handover + [{"restart": True}], base_query(), False, clause=cl_ho)
    answer("XD-053", q_reread, accepted_handover + [{"restart": True}, {"all_sources": []}], base_query(), True,
           kind="positive", clause=cl_ho)
    retired_v02 = [{"ingest": rec_v02, "source": "mirror-a"}, {"trust": []}]
    answer("XD-053", q_retire_process, retired_v02, base_query(), True, kind="positive", clause=cl_upd)
    answer("XD-053", q_third_row, retired_v02 + [{"restart": True}], base_query(), False, clause=cl_ho)

    # Floors, their ends, and needs that they cannot affect.
    floor5 = state_key(free1, 5)
    floor_state = successor_state(floors=[floor5])
    free5 = base_offer(sequence=5, release="v5", expires=EXP, rails=[])
    free6 = base_offer(sequence=6, release="v6", expires=EXP, rails=[])
    answer("XD-054", q_floor_row, handover_steps(floor_state, first), base_query(), False, clause=cl_ho)
    answer("XD-054", q_floor_row, handover_steps(floor_state, {"all_sources": []}), base_query(), False, clause=cl_ho)
    answer("XD-054", q_floor_row,
           handover_steps(floor_state, {"all_sources": [sign_ref(free5, "service_a")]}),
           base_query(), True, cand_free(seq=5, release="v5"), kind="positive", clause=cl_ho)
    answer("XD-054", q_floor_row,
           handover_steps(floor_state, {"all_sources": [sign_ref(free6, "service_a")]}),
           base_query(), True, cand_free(seq=6, release="v6"), kind="positive", clause=cl_ho)
    answer("XD-054", q_floor_row, handover_steps(floor_state), base_query(capability="other.cap"), True,
           kind="positive", clause=cl_ho)
    answer("XD-054", q_other_issuer, handover_steps(floor_state, {"ingest": sign_ref(svc_b1, "service_b"), "source": "m"}),
           base_query(issuers=["demo:service-b"]), True, cand_free(issuer="demo:service-b", release="vb1"),
           kind="positive", clause=cl_ho)
    answer("XD-054", q_floor_form, handover_steps(successor_state([sign_ref(free2, "service_a")], floors=[state_key(free1, 1)])),
           base_query(), True, cand_free(seq=2, release="v2"), kind="positive", clause="INTERFACE.md, The state for a successor")
    answer("XD-054", q_floor_form, handover_steps(successor_state([sign_ref(free2, "service_a")], floors=[state_key(free1, 2)])),
           base_query(), True, cand_free(seq=2, release="v2"), kind="positive", clause="INTERFACE.md, The state for a successor")
    answer("XD-054", q_floor_form, handover_steps(successor_state([sign_ref(free1, "service_a")], dropped=[state_key(free1, 2)])),
           base_query(), False, clause="INTERFACE.md, The state for a successor")
    settlement_floor = successor_state(floors=[state_key(set1, 5)])
    answer("XD-054", q_hide, handover_steps(settlement_floor, {"ingest": sign_ref(svc1, "service_a"), "source": "m"}),
           base_query(), False, clause=cl_s3_6)
    other_settler_service = base_offer(rails=[base_rail(allowed_issuers=["demo:settlement-b"])])
    answer("XD-054", q_hide,
           handover_steps(settlement_floor, {"ingest": sign_ref(other_settler_service, "service_a"), "source": "m"}),
           base_query(), True, kind="positive", clause=cl_s3_6)

    # Unreadable handed-over records taint every need and survive a source reread.
    bad_handed_records = ["{", '{"issuer":"demo:service","issuer":"demo:settlement"}', raw_json(free1)]
    unreadable_states = [successor_state([sign_ref(free1, "service_a")], unreadable=True)]
    unreadable_states += [successor_state([sign_ref(free1, "service_a"), bad]) for bad in bad_handed_records]
    for bad_state in unreadable_states:
        answer("XD-055", q_unreadable_row, handover_steps(bad_state, {"all_sources": []}),
               base_query(), False, cand_free(), clause=cl_ho)
    answer("XD-055", q_unreadable_row, handover_steps(unreadable_states[-1]), base_query(issuers=["demo:service-b"]),
           False, clause=cl_ho)
    for bad_state in unreadable_states[1:]:
        add("unresolved", cl_ho, q_unreadable_row, handover_steps(bad_state, {"all_sources": []}), None,
            op="directory.export", regression="XD-055",
            expect={"status": "ok", "value": {"records": {"$type": "list_of_nonempty_str", "min_items": 1},
                                               "refused": False, "unreadable": True}})
    refused_state = successor_state([sign_ref(free1, "service_a")], refused=True)
    answer("XD-055", q_first_row, handover_steps(refused_state),
           base_query(), False, cand_free(), clause=cl_ho)
    answer("XD-055", q_first_row, handover_steps(refused_state),
           base_query(issuers=["demo:service-b"]), False, clause=cl_ho)
    answer("XD-055", q_reread, handover_steps(refused_state, {"all_sources": []}),
           base_query(), True, cand_free(), kind="positive", clause=cl_ho)
    answer("XD-055", q_reread, handover_steps(refused_state, {"all_sources": []}),
           base_query(issuers=["demo:service-b"]), True, kind="positive", clause=cl_ho)
    # A refused record was read all the same.
    answer("XD-055", q_reread, handover_steps(refused_state, {"all_sources": [sign_ref(free2, "other_a")]}),
           base_query(), True, cand_free(), kind="positive", clause=cl_ho)

    # Request shape, including the exact successor-state members.
    q_request = "After that, everything has exactly the form that this page gives, or it is `MALFORMED`: a request has the members `id`, `op` and `input`, an input, a step and an entry have the members named below with their types, and a name in them, such as `source` or the `issuer` of an entry of `trust`, is an identifier of the profile."
    q_first = "It can only be the first step."
    malformed = {"status": "refused", "class": ["MALFORMED"]}

    def request(quote, op, inp, clause="INTERFACE.md, Operations"):
        nonlocal n
        n += 1
        c.append(case(f"DIR-{n:03d}", "negative", clause, quote, op, inp, malformed, regression="XD-056"))

    request(q_request, "offer.verify", {"record": sign_ref(free1, "service_a")})
    request(q_request, "directory.export", {})
    add("negative", cl_if, q_first, [{"now": NOW}, {"handover": successor_state()}], base_query(),
        expect=malformed, regression="XD-056")
    for bad_state in (
        {"records": [], "refused": False, "dropped": [], "unreadable": False},
        successor_state() | {"extra": False},
        successor_state() | {"records": "not-a-list"},
        successor_state(floors=[{name: free1[name] for name in ("issuer", "role", "capability", "audience")}]),
        successor_state(floors=[state_key(free1, 0)]),
    ):
        add("negative", "INTERFACE.md, The state for a successor", q_request,
            [{"handover": bad_state}], base_query(), expect=malformed, regression="XD-056")
    for wrong_step in ({"restart": False}, {"ingest": sign_ref(free1, "service_a"), "source": ""},
                       {"ingest": sign_ref(free1, "service_a"), "source": "a b"}):
        add("negative", "INTERFACE.md, Operations", q_request, [wrong_step], base_query(),
            expect=malformed, regression="XD-056")
    for wrong_entry in ({"issuer": ""}, {"roles": ["reader"]}, {"public_key": "zz"}):
        add("negative", "INTERFACE.md, Operations", q_request, [first], base_query(),
            trust=[TRUST[0] | wrong_entry], expect=malformed, regression="XD-056")
    n += 1
    c.append(case(f"DIR-{n:03d}", "positive", "INTERFACE.md, Operations", "`capabilities` needs no input and does not look at it.",
                  "capabilities", "not an object", {"status": "ok", "value": {}}, regression="XD-056"))

    # A successor can be a predecessor, and a handed-over conflict stays one.
    chained_floor = state_key(free1, 4)
    chained_drop = state_key(svc_b1, 1)
    chained_state = successor_state([sign_ref(free1, "service_a"), sign_ref(svc_b1, "service_b")], dropped=[chained_drop],
                                    floors=[chained_floor], unreadable=True)
    add("unresolved", cl_ho, "The predecessor adds what the records do not show:",
        handover_steps(chained_state), None, op="directory.export",
        expect={"status": "ok", "value": {"records": {"$type": "list_of_nonempty_str", "min_items": 1},
                                           "dropped": [chained_drop], "floors": [chained_floor], "unreadable": True}})
    for higher in ([state_key(free1, 3)], [state_key(svc_b1, 1)]):
        add("unresolved", "INTERFACE.md, The state for a successor", q_floor_form,
            handover_steps(successor_state([sign_ref(free1, "service_a")], dropped=higher)), None, op="directory.export",
            expect={"status": "ok", "value": {"dropped": [], "floors": higher, "refused": False, "unreadable": False}})
    conflict_state = successor_state([sign_ref(free1, "service_a"), sign_ref(free1_alt, "other_a")])
    answer(None, q_conf_ho, handover_steps(conflict_state), base_query(), False,
           clause=cl_ho, trust=trust_svc_only_a)
    answer(None, q_conf_ho, handover_steps(conflict_state), base_query(), False, clause=cl_ho, trust=[])
    answer(None, q_conf_ho, handover_steps(conflict_state, {"ingest": sign_ref(free2, "service_a"), "source": "m"}),
           base_query(), True, cand_free(seq=2, release="v2"), kind="positive", clause=cl_ho, trust=trust_svc_only_a)

    # --- XD-057: a signing key that is accepted later (AMB-054) ---
    q_later = "When the authentication profile accepts a signature that it did not accept before, for example by a new key, by a key that is accepted again, or by a key with a wider scope, this is a gap like a refused key: it concerns all answers until the sources were read again."
    q_less = "A change that only takes something away opens no gap."
    q_wider = "When the new list accepts a key for an issuer, a role, an audience or a capability for which the old list did not accept it, a signing key was accepted later in the words of the profile."
    q_same_trust = "The order of the list, a repeated entry and an entry that is split in two change nothing."
    q_refused_member = "| `refused` | `true` when a key had to be refused, or a signing key was accepted later, and the sources were not read again since |"
    cl_if_state = "INTERFACE.md, The state for a successor"

    def signer(key, issuer="demo:service", roles=("service",), audiences=("demo",), capabilities=None):
        entry = {"issuer": issuer, "public_key": KEYS[key]["public_key"], "roles": list(roles), "audiences": list(audiences)}
        return entry if capabilities is None else entry | {"capabilities": list(capabilities)}

    only_a, only_other = [signer("service_a")], [signer("other_a")]
    both = only_a + only_other
    cap = "temporal-standing.examine"
    offer_a, offer_b = sign_ref(free1, "service_a"), sign_ref(svc_b1, "service_b")
    withdrawal = sign_ref(wd2, "other_a")
    # The withdrawal was refused, since its key was not accepted yet. The old offer may be withdrawn.
    missed = [first, wd2_k2, {"trust": both}]
    answer("XD-057", q_later, missed, base_query(), False, cand_free(), clause=cl_upd, trust=only_a)
    answer("XD-057", q_reread, missed + [{"all_sources": [offer_a, withdrawal]}], base_query(), True,
           kind="positive", clause=cl_ho, trust=only_a)
    answer("XD-057", q_reread, missed + [{"all_sources": [offer_a]}], base_query(), True, cand_free(),
           kind="positive", clause=cl_ho, trust=only_a)
    # One record that arrives is no reading of all sources.
    answer("XD-057", q_first_row, missed + [wd2_k2], base_query(), False, clause=cl_ho, trust=only_a)
    # The gap goes through a restart and a further change of the keys.
    answer("XD-057", q_first_row, missed + [{"restart": True}], base_query(), False, cand_free(), clause=cl_ho, trust=only_a)
    answer("XD-057", q_first_row, missed + [{"trust": only_a}], base_query(), False, cand_free(), clause=cl_ho, trust=only_a)
    answer("XD-057", q_reread, missed + [{"restart": True}, {"all_sources": [offer_a, withdrawal]}], base_query(), True,
           kind="positive", clause=cl_ho, trust=only_a)
    # It arises again after a reading, and also when no record has arrived yet.
    answer("XD-057", q_reread, [first, {"all_sources": [offer_a]}, {"trust": both}], base_query(), False, cand_free(),
           clause=cl_ho, trust=only_a)
    answer("XD-057", q_later, [{"trust": both}, first], base_query(), False, cand_free(), clause=cl_upd, trust=only_a)
    # A key that was accepted, retired and accepted again. What it signed in between was refused.
    pause = [first, {"trust": only_a}, wd2_k2, {"trust": both}]
    answer("XD-057", q_later, pause, base_query(), False, cand_free(), clause=cl_upd, trust=both)
    answer("XD-057", q_reread, pause + [{"all_sources": [offer_a, withdrawal]}], base_query(), True,
           kind="positive", clause=cl_ho, trust=both)
    # One key takes the place of another.
    answer("XD-057", q_later, [first, {"trust": only_other}], base_query(), False, clause=cl_upd, trust=only_a)
    # An issuer whose offer was refused before its key was accepted. The gap concerns every need.
    with_b = only_a + [signer("service_b", issuer="demo:service-b")]
    refused_b = [first, {"ingest": offer_b, "source": "mirror-b"}, {"trust": with_b}]
    answer("XD-057", q_later, refused_b, base_query(issuers=["demo:service-b"]), False, clause=cl_upd, trust=only_a)
    answer("XD-057", q_later, refused_b, base_query(issuers=["demo:service"]), False, cand_free(), clause=cl_upd, trust=only_a)
    answer("XD-057", q_reread, refused_b + [{"all_sources": [offer_a, offer_b]}], base_query(issuers=["demo:service-b"]), True,
           cand_free(issuer="demo:service-b", release="vb1"), kind="positive", clause=cl_ho, trust=only_a)
    answer("XD-057", q_closed_list, refused_b, base_query(issuers=[]), True, kind="positive", clause=cl_s3_6, trust=only_a)
    # A wider scope: another role, another audience, another capability, and all capabilities in place of some.
    for narrow, wide in (
        ([signer("service_a")], [signer("service_a", roles=("service", "adapter"))]),
        ([signer("service_a")], [signer("service_a", audiences=("demo", "other"))]),
        ([signer("service_a", capabilities=(cap,))], [signer("service_a", capabilities=(cap, "other.cap"))]),
        ([signer("service_a", capabilities=(cap,))], [signer("service_a")]),
        # The new entry also joins the first role with the second audience.
        ([signer("service_a"), signer("service_a", roles=("adapter",), audiences=("other",))],
         [signer("service_a", roles=("service", "adapter"), audiences=("demo", "other"))]),
    ):
        answer("XD-057", q_wider, [first, {"trust": wide}], base_query(), False, cand_free(), clause=cl_if, trust=narrow)
        answer("XD-057", q_less, [first, {"trust": narrow}], base_query(), True, cand_free(),
               kind="positive", clause=cl_upd, trust=wide)
    # Nothing new is accepted: a retired key, another order, a repeated entry, a split entry.
    answer("XD-057", q_less, [first, wd2_k2, {"trust": only_a}], base_query(), True, kind="positive", clause=cl_upd, trust=both)
    two_roles = [signer("service_a", roles=("service", "adapter"))]
    for before, after in (
        (both, both), (both, only_other + only_a), (only_a, only_a + only_a),
        (two_roles, [signer("service_a"), signer("service_a", roles=("adapter",))]),
        (only_a, [signer("service_a"), signer("service_a", capabilities=(cap,))]),
    ):
        answer("XD-057", q_same_trust, [first, {"trust": after}], base_query(), True, cand_free(),
               kind="positive", clause=cl_if, trust=before)
    # A higher sequence still ends a dropped signature when its key was accepted all the time.
    answer("XD-057", q_drop_row,
           handover_steps(successor_state([sign_ref(free1, "other_a")], dropped=[state_key(free1, 1)]),
                          {"ingest": sign_ref(free2, "service_a"), "source": "m"}),
           base_query(), True, cand_free(seq=2, release="v2"), kind="positive", clause=cl_ho, trust=trust_svc_only_a)
    # The successor learns of the gap.
    for steps, refused in ((missed, True), (missed + [{"restart": True}], True), (missed + [{"all_sources": [offer_a]}], False),
                           ([first, wd2_k2], False)):
        add("unresolved" if refused else "positive", cl_if_state, q_refused_member, steps, None, op="directory.export", regression="XD-057",
            trust=only_a, expect={"status": "ok", "value": {"refused": refused, "dropped": [], "floors": [], "unreadable": False}})

    # --- XD-058: the form of a public key ---
    q_key_form = "A public key has 64 lowercase hexadecimal digits. Anything else is `MALFORMED`."
    capital = [TRUST[0] | {"public_key": TRUST[0]["public_key"].upper()}]
    assert capital[0]["public_key"] != TRUST[0]["public_key"]
    for trust, steps in ((capital, [first]), (only_a, [first, {"trust": capital}])):
        add("negative", "INTERFACE.md, The authentication profile of the suite", q_key_form, steps, base_query(),
            trust=trust, expect=malformed, regression="XD-058")

    return c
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

    def add(kind, clause, quote, rows, observer="obs:a", scope="scope:1", now=NOW,
            expect=None, open_text=None, allow=None, regression=None):
        nonlocal n
        n += 1
        inp = {"observer": observer, "scope": scope, "now": now, "rows": rows}
        c.append(case(f"EVD-{n:03d}", kind, clause, quote, "evidence.assess", inp,
                      expect, open_text, allow, regression))

    cl_if = "INTERFACE.md, evidence.assess"
    cl_p4 = "PROFILE.md section 4"
    cl_sd6 = "README.md SD-06"
    cl_sd7 = "README.md SD-07"
    cl_sd8 = "README.md SD-08"

    q_chain = "A unit whose history does not form one chain counts as `unknown` once and does not end the operation."
    q_two_fee = "If a unit has more than one fee and no explicit partition that sums to the total, a reader MUST withhold independent paid support for it and MUST NOT invent a split."
    q_disp_ind = "A row that is disputed or not independent counts as `unknown`, also when it says `adverse`."
    q_mat = "Paid support also needs the time of finality and the time of maturity, and counts from that second on. Maturity concerns the payment. It never hides a supported result of the work."
    q_exp = "integer seconds. The payment is mature from the second `mature` on. Expiry is exclusive."
    q_series = "`series` is the asset or funding series. For KNC it is `KNC-GENESIS`."
    q_net = "retained eligible fee in the smallest unit as decimal text, 0 to 9007199254740991"
    q_sum = "The sum `net` can exceed the range of one row and stays exact."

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
    # EVD-005: Service paid (100), adapter free (0).
    s_adap = subj(issuer="demo:adapter", role="adapter", release="a1", basis="basis-a1")
    add("positive", cl_p4, "Both can receive role-specific credit for verified work.",
        [row(net="100"),
         row(subject=s_adap, funding="free", funder=None, net="0")],
        expect={"status": "ok", "value": [
            out_entry(useful=1, funders=1, net="100"),
            out_entry(subject=s_adap, useful=1, funders=0, net="0"),
        ]})

    # EVD-006 (OP-16 settled): two fees on one unit (95 and 5) -> both useful: 1, funders: 0, net: "0".
    add("positive", cl_p4, q_two_fee,
        [row(net="95"),
         row(subject=s_adap, net="5")],
        expect={"status": "ok", "value": [
            out_entry(useful=1, funders=0, net="0"),
            out_entry(subject=s_adap, useful=1, funders=0, net="0"),
        ]})

    # EVD-007 (OP-16 settled): two fees on one unit (100 and 100) -> both useful: 1, funders: 0, net: "0".
    add("negative", cl_p4, q_two_fee,
        [row(net="100"),
         row(subject=s_adap, net="100")],
        expect={"status": "ok", "value": [
            out_entry(useful=1, funders=0, net="0"),
            out_entry(subject=s_adap, useful=1, funders=0, net="0"),
        ]})

    # 5. Corrections: partial refund, full refund, adverse correction, chain out-of-order.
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

    add("positive", cl_if, "`corrects` names the revision of the same unit and subject that this row replaces, or `null`",
        [row(revision="rev-3", corrects="rev-2", net="15"),
         row(revision="rev-1", net="100"),
         row(revision="rev-2", corrects="rev-1", net="50")],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=1, net="15")]})

    # 6. EVD-012..EVD-014 (OP-17 settled): broken chain counts once as unknown, status ok.
    add("unresolved", cl_if, q_chain,
        [row(revision="rev-2", corrects="rev-missing", net="30")],
        expect={"status": "ok", "value": [out_entry(unknown=1)]})

    add("unresolved", cl_if, q_chain,
        [row(revision="rev-1", corrects="rev-1", net="30")],
        expect={"status": "ok", "value": [out_entry(unknown=1)]})

    add("unresolved", cl_if, q_chain,
        [row(revision="rev-1", corrects="rev-2", net="30"),
         row(revision="rev-2", corrects="rev-1", net="20")],
        expect={"status": "ok", "value": [out_entry(unknown=1)]})

    # 7. Refund in part and full across two funders.
    add("positive", cl_sd8, "A refunded fee may remove funded support while independent evidence of useful work survives.",
        [row(unit="u1", funder="funder:1", revision="r1", net="60"),
         row(unit="u1", funder="funder:1", revision="r2", corrects="r1", net="0"),
         row(unit="u2", funder="funder:2", revision="r1", net="50")],
        expect={"status": "ok", "value": [out_entry(useful=2, funders=1, net="50")]})

    # 8. Dispute of payment and dispute of result (EVD-017..EVD-018 settled per OP-18).
    add("positive", cl_p4, "Only the payment is disputed, or its reversal is ambiguous | Preserve the supported result | Held",
        [row(payment_disputed=True, net="50")],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=0, net="0")]})

    add("unresolved", cl_if, q_disp_ind,
        [row(disputed=True, net="50")],
        expect={"status": "ok", "value": [out_entry(unknown=1)]})

    add("unresolved", cl_if, q_disp_ind,
        [row(outcome="adverse", disputed=True, net="50")],
        expect={"status": "ok", "value": [out_entry(unknown=1)]})

    # 9. Late maturity and finality (EVD-019 = XD-003; EVD-021 settled per OP-19).
    add("positive", cl_p4, q_mat,
        [row(mature=NOW + 1, final=True, net="30")],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=0, net="0")]},
        regression="XD-003")

    add("positive", cl_p4, "None until finality and maturity",
        [row(mature=NOW - 100, final=False, net="30")],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=0, net="0")]})

    add("positive", cl_p4, q_mat,
        [row(mature=NOW, final=True, net="30")],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=1, net="30")]})

    # 10. Expiry: 1 second before, at, and after; expired adverse.
    add("positive", cl_if, q_exp,
        [row(expires=NOW + 1)],
        expect={"status": "ok", "value": [out_entry(useful=1, expired=0, funders=1, net="30")]})

    add("negative", cl_if, q_exp,
        [row(expires=NOW)],
        expect={"status": "ok", "value": [out_entry(useful=0, expired=1, funders=0, net="0")]})

    add("negative", cl_if, q_exp,
        [row(expires=NOW - 1)],
        expect={"status": "ok", "value": [out_entry(useful=0, expired=1, funders=0, net="0")]})

    add("negative", cl_p4, "`EXPIRED` holds candidates whose evidence has run out.",
        [row(outcome="adverse", expires=NOW)],
        expect={"status": "ok", "value": [out_entry(adverse=0, expired=1, funders=0, net="0")]})

    # 11. Funding kinds: related, sponsored, free, other, null funder (EVD-030 settled per OP-20).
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

    add("positive", cl_sd7, "Measure distinct effective funders and recurrence under a declared policy.",
        [row(funding="independent_knc", funder=None, net="50")],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=0, net="0")]})

    # 12. Unknown, adverse, and non-independent observations (EVD-033..EVD-034 settled per OP-21).
    add("unresolved", cl_p4, "None toward useful-service credibility",
        [row(outcome="unknown", net="50")],
        expect={"status": "ok", "value": [out_entry(unknown=1, funders=0, net="0")]})

    add("negative", cl_p4, "None toward useful-service credibility",
        [row(outcome="adverse", net="50")],
        expect={"status": "ok", "value": [out_entry(adverse=1, funders=0, net="0")]})

    add("unresolved", cl_if, q_disp_ind,
        [row(outcome="useful", independent=False, net="50")],
        expect={"status": "ok", "value": [out_entry(unknown=1)]})

    add("unresolved", cl_if, q_disp_ind,
        [row(outcome="adverse", independent=False, net="50")],
        expect={"status": "ok", "value": [out_entry(unknown=1)]})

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
    add("positive", cl_p4, "A change of any other member is a new basis, also under the same release label.",
        [row(unit="u1", subject=subj(basis="basis-1"), net="30"),
         row(unit="u2", subject=s_b2, net="40")],
        expect={"status": "ok", "value": [
            out_entry(subject=subj(basis="basis-1"), useful=1, funders=1, net="30"),
            out_entry(subject=s_b2, useful=1, funders=1, net="40"),
        ]})

    # 15. EVD-040..EVD-042 (OP-17 settled): conflicting revisions on one unit -> ok, unknown: 1.
    add("unresolved", cl_if, q_chain,
        [row(revision="rev-1", corrects=None, outcome="useful", net="30"),
         row(revision="rev-2", corrects=None, outcome="useful", net="50")],
        expect={"status": "ok", "value": [out_entry(unknown=1)]})

    add("unresolved", cl_if, q_chain,
        [row(revision="rev-1", corrects=None, net="30"),
         row(revision="rev-2a", corrects="rev-1", net="20"),
         row(revision="rev-2b", corrects="rev-1", net="10")],
        expect={"status": "ok", "value": [out_entry(unknown=1)]})

    add("unresolved", cl_if, q_chain,
        [row(revision="rev-1", outcome="useful", net="30"),
         row(revision="rev-1", outcome="adverse", net="0")],
        expect={"status": "ok", "value": [out_entry(unknown=1)]})

    # 16. Row net limits and exact decimal sums (EVD-043 updated within row limit; EVD-044 settled per OP-22).
    add("positive", cl_if, q_net,
        [row(unit="u1", funder="funder:1", net="4503599627370495"),
         row(unit="u2", funder="funder:2", net="4503599627370496")],
        expect={"status": "ok", "value": [out_entry(useful=2, funders=2, net="9007199254740991")]})

    add("positive", cl_if, q_sum,
        [row(unit="u1", funder="funder:1", net="9007199254740991"),
         row(unit="u2", funder="funder:2", net="9007199254740991")],
        expect={"status": "ok", "value": [out_entry(useful=2, funders=2, net="18014398509481982")]})

    # --- 17. New evidence cases (EVD-045..EVD-049) ---
    # EVD-045 (OP-17 second case): broken unit does not affect another healthy unit in the same call.
    add("positive", cl_p4, "A correction of an unknown revision, a loop, two corrections of one revision and two different rows with one revision hold that unit. It is unresolved, and other units are not affected.",
        [row(unit="u-broken", revision="rev-2", corrects="rev-missing", net="30"),
         row(unit="u-good", revision="rev-1", corrects=None, net="30")],
        expect={"status": "ok", "value": [out_entry(useful=1, unknown=1, funders=1, net="30")]})

    # EVD-046 (OP-22 negative): row net above 9007199254740991 refused as MALFORMED.
    add("negative", cl_if, q_net,
        [row(net="9007199254740992")],
        expect={"status": "refused", "class": ["MALFORMED"]})

    # EVD-047 (series case): another asset series counts useful work, KNC support is zero.
    add("positive", cl_if, q_series,
        [row(series="OTHER-SERIES", funding="independent_knc", funder="funder:1", net="50")],
        expect={"status": "ok", "value": [out_entry(useful=1, funders=0, net="0")]})

    # EVD-048: negative net refused as MALFORMED.
    add("negative", cl_if, q_net,
        [row(net="-1")],
        expect={"status": "refused", "class": ["MALFORMED"]})

    # EVD-049: different series with same (authority, operation, unit) are two distinct economic units.
    add("positive", cl_p4, "The economic unit is (series, source authority, original operation, delivered unit), where the series is the asset or funding series that the source authority records.",
        [row(series="KNC-GENESIS", net="30"),
         row(series="OTHER-SERIES", funding="other", funder="funder:2", net="50")],
        expect={"status": "ok", "value": [out_entry(useful=2, funders=1, net="30")]})


    # --- 18. Cases from generated inputs. The expected numbers follow the part "Counting" of the profile. ---
    cl_count = "PROFILE.md section 4, Counting"

    def count(tag, quote, rows, *entries, kind="unresolved", now=NOW):
        add(kind, cl_count, quote, rows, now=now, expect={"status": "ok", "value": list(entries)}, regression=tag)

    def later(**over):
        return row(**{"revision": "rev-2", "corrects": "rev-1", **over})

    adapter = subj(issuer="demo:adapter", role="adapter")
    second = subj(issuer="demo:service-b")
    settler = subj(issuer="demo:settlement", role="settlement")

    # Circles and parties (XD-016).
    q_party = "A funder is not independent when it is the issuer of a subject in the unit, when it is an account of the start allocation or the endowment, or when the rows show a circle."
    q_leads = "When the payments in the series `KNC-GENESIS` lead from the issuer back to the funder, the support of that history counts for nobody."
    q_any = "The last row of an intact history counts, every row of a broken one, also when it is disputed, sponsored or not final."
    q_past = "A history that has expired no longer counts here, so an old purchase in the other direction does not cancel a current fee for ever."
    count("XD-016", q_party, [row(funder="demo:service")], out_entry(useful=1), kind="negative")
    count("XD-016", q_party, [row(funder="demo:settlement"), row(subject=settler, funder=None, net="0")],
          out_entry(useful=1), out_entry(useful=1, subject=settler), kind="negative")
    back = dict(subject=second, unit="unit-2", funder="demo:service")
    first = row(funder="demo:service-b")
    count("XD-016", q_leads, [first, row(**back)], out_entry(useful=1), out_entry(useful=1, subject=second), kind="negative")
    third = subj(issuer="demo:service-c")
    count("XD-016", q_leads, [first, row(**{**back, "funder": "demo:service-c"}), row(subject=third, unit="unit-3", funder="demo:service")],
          out_entry(useful=1), out_entry(useful=1, subject=second), out_entry(useful=1, subject=third), kind="negative")
    for mark in [{"funding": "sponsored"}, {"final": False}, {"payment_disputed": True}, {"mature": NOW + 1}]:
        count("XD-016", q_any, [first, row(**back, **mark)], out_entry(useful=1), out_entry(useful=1, subject=second), kind="negative")
    count("XD-016", q_any, [first, row(**back, disputed=True)], out_entry(useful=1), out_entry(unknown=1, subject=second))
    count("XD-016", q_any, [first, row(**back, corrects="rev-missing")], out_entry(useful=1), out_entry(unknown=1, subject=second))
    count("XD-016", q_past, [first, row(**back, expires=NOW)],
          out_entry(useful=1, funders=1, net="30"), out_entry(expired=1, subject=second), kind="positive")
    count("XD-016", q_any, [first, row(**back), row(**{**back, "revision": "rev-2", "corrects": "rev-1", "net": "0"})],
          out_entry(useful=1, funders=1, net="30"), out_entry(useful=1, subject=second), kind="positive")
    count("XD-016", "A circle through another series, through a party outside the rows or with a part that has expired stays invisible to this rule.",
          [first, row(**back, series="EUR")], out_entry(useful=1, funders=1, net="30"), out_entry(useful=1, subject=second), kind="positive")

    # What a correction may change (XD-017).
    q_must = "It MUST NOT change the funder or the class of funding, raise the amount, set an earlier observation or maturity, or set a later expiry."
    q_may = "A correction may change the outcome, the marks for independence, dispute and finality, lower the amount, set an earlier expiry, and set a later observation or maturity."
    for change in [{"funder": "funder:2"}, {"net": "31"}, {"observed": NOW - 501}, {"mature": NOW - 101}, {"expires": NOW + 501}]:
        count("XD-017", q_must, [row(), later(**change)], out_entry(unknown=1))
    count("XD-017", q_must, [row(funding="sponsored"), later()], out_entry(unknown=1))
    count("XD-017", q_may, [row(), later(net="20", expires=NOW + 400, observed=NOW - 400, mature=NOW - 50)],
          out_entry(useful=1, funders=1, net="20"), kind="positive")
    count("XD-017", q_may, [row(outcome="adverse", independent=False, disputed=True, payment_disputed=True, final=False), later()],
          out_entry(useful=1, funders=1, net="30"), kind="positive")

    # One subject for each role of a unit, and what a broken history does to the unit (XD-018).
    q_two = "Two subjects in one role of one unit contradict each other, since one of them delivered it."
    q_name = "A name that the history does not hold is an unknown revision, also when another unit uses the same name."
    q_open_money = "No role of that unit has independent paid support. The supported work of another role stays."
    count("XD-018", q_two, [row(), row(subject=second, net="0")], out_entry(unknown=1), out_entry(unknown=1, subject=second))
    count("XD-018", q_two, [row(), row(subject=subj(basis="basis-2"))], out_entry(unknown=1), out_entry(unknown=1, subject=subj(basis="basis-2")))
    count("XD-018", q_name, [row(), later(unit="unit-2")], out_entry(useful=1, unknown=1, funders=1, net="30"))
    count("XD-018", q_open_money, [row(), later(subject=adapter, net="0")], out_entry(useful=1), out_entry(unknown=1, subject=adapter))

    # Expired and broken (XD-019).
    q_gone = "When every row of a broken history has expired, it counts as expired, since it makes no present claim."
    count("XD-019", q_gone, [row(corrects="rev-missing", expires=NOW)], out_entry(expired=1))
    count("XD-019", q_gone, [row(corrects="rev-missing", expires=NOW), row(revision="rev-3", corrects="rev-missing")], out_entry(unknown=1))
    count("XD-019", q_gone, [row(), row(subject=adapter, corrects="rev-missing", expires=NOW, net="0")],
          out_entry(useful=1, funders=1, net="30"), out_entry(expired=1, subject=adapter))

    # Which fees of a unit count (XD-020).
    q_fee = "The last row of an intact history decides, any row of a broken one. An expired fee is still a fee."
    fee = dict(subject=adapter, funder="funder:2")
    count("XD-020", q_fee, [row(), row(**fee, net="5"), later(**fee, net="0")],
          out_entry(useful=1, funders=1, net="30"), out_entry(useful=1, subject=adapter), kind="positive")
    count("XD-020", q_fee, [row(), row(**fee, net="5", expires=NOW)], out_entry(useful=1), out_entry(expired=1, subject=adapter), kind="negative")
    count("XD-020", q_fee, [row(), row(**fee, net="5", expires=NOW, corrects="rev-missing")],
          out_entry(useful=1), out_entry(expired=1, subject=adapter), kind="negative")

    # Rows from after the time of the assessment (XD-022).
    q_upto = "It uses the rows of that observer and scope that were observed up to that time."
    count("XD-022", q_upto, [row(observed=NOW + 1, mature=NOW + 1)], kind="negative")
    count("XD-022", q_upto, [row(), later(observed=NOW + 1, mature=NOW + 1, net="0")], out_entry(useful=1, funders=1, net="30"), kind="positive")
    count("XD-022", q_upto, [row(observed=NOW, mature=NOW)], out_entry(useful=1, funders=1, net="30"), kind="positive")

    # A revision needs a name (XD-023).
    for change in [{"revision": None}, {"revision": ""}, {"corrects": "a b"}, {"corrects": 1}]:
        add("negative", cl_if, "identifiers as text. `corrects` names the revision of the same unit and subject that this row replaces, or `null`",
            [row(**change)], expect={"status": "refused", "class": ["MALFORMED"]}, regression="XD-023")

    # A name from another unit or role leaves the other history alone (XD-025).
    q_names = "A name that the history does not hold is an unknown revision, also when another unit uses the same name."
    count("XD-025", q_names, [row(), row(subject=second, unit="unit-2", revision="rev-9", corrects="rev-1", funder="funder:2")],
          out_entry(useful=1, funders=1, net="30"), out_entry(unknown=1, subject=second))
    count("XD-025", q_names, [row(corrects="rev-2"), row(subject=second, unit="unit-2", revision="rev-2", corrects="rev-1", funder="funder:2")],
          out_entry(unknown=1), out_entry(unknown=1, subject=second))
    q_stays = "Whoever took part in a unit stays a party of it, also when that part has expired."
    count("XD-025", q_stays, [row(funder=adapter["issuer"]), row(subject=adapter, funder=None, funding="free", net="0", expires=NOW)],
          out_entry(useful=1), out_entry(expired=1, subject=adapter), kind="negative")
    q_every = "The last row of an intact history counts, every row of a broken one"
    count("XD-025", q_every, [row(funder=second["issuer"]),
                              row(subject=second, unit="unit-2", funder="demo:service", corrects="rev-missing", expires=NOW),
                              row(subject=second, unit="unit-2", revision="rev-3", funder="funder:2", corrects="rev-missing")],
          out_entry(useful=1), out_entry(unknown=1, subject=second), kind="negative")

    # The amount is decimal text (XD-027).
    for net in (True, 1, None, "030", "+30", " 30", "-0", "30.0"):
        add("negative", cl_if, "decimal text, 0 to 9007199254740991, without sign, space or leading zero. Another JSON type is malformed",
            [row(net=net)], expect={"status": "refused", "class": ["MALFORMED"]}, regression="XD-027")

    # A row from a later time is not used, and its name does not catch a correction (XD-030).
    q_time = "It uses the rows of that observer and scope that were observed up to that time."
    tomorrow = row(funder="funder:2", observed=NOW + 1)
    count("XD-030", q_time, [tomorrow, row(), later()], out_entry(useful=1, funders=1, net="30"))
    count("XD-030", q_time, [later(), tomorrow, row()], out_entry(useful=1, funders=1, net="30"))

    # Two different first rows with one name stay a contradiction when a correction follows.
    q_one = "It is intact when exactly one row corrects nothing, every other row corrects the row before it, no row is corrected twice, and all rows name one subject."
    count(None, q_one, [row(), row(funder="funder:2"), later()], out_entry(unknown=1))
    count(None, q_one, [row(), row(), later()], out_entry(useful=1, funders=1, net="30"), kind="positive")

    # A name belongs to one row of a history (XD-031).
    q_name = "A name belongs to one row: when two different rows of a history carry it, a correction of that name leads nowhere and the history is broken."
    again = later(revision="rev-1", net="20")
    count("XD-031", q_name, [row(), again], out_entry(unknown=1))
    count("XD-031", q_name, [row(), later(), later(revision="rev-1", corrects="rev-2", net="20")], out_entry(unknown=1))
    count("XD-031", q_name, [row(), later(), later()], out_entry(useful=1, funders=1, net="30"), kind="positive")

    # A digest identifies one row anywhere (XD-036).
    q_digest = "A name of the form `sha256:` with 64 lowercase hexadecimal digits identifies one row anywhere: a correction of it can lead to a row of another unit or role."
    q_twice = "When two different rows carry it, a correction of it leads nowhere."
    q_local = "Every other name belongs to its unit and role"
    ref = "sha256:" + "a" * 64
    paid_entry = {"useful": 1, "funders": 1, "net": "30"}

    def refers(kind, quote, rows, *entries):
        add(kind, cl_if, quote, rows, expect={"status": "ok", "value": list(entries)}, regression="XD-036")

    elsewhere = row(subject=second, unit="unit-2", corrects=ref)
    refers("unresolved", q_digest, [row(revision=ref), elsewhere], out_entry(unknown=1), out_entry(unknown=1, subject=second))
    refers("unresolved", q_digest, [elsewhere, row(revision=ref)], out_entry(unknown=1), out_entry(unknown=1, subject=second))
    refers("unresolved", q_digest, [row(revision=ref), row(subject=adapter, corrects=ref, net="0", funder=None)],
           out_entry(unknown=1), out_entry(unknown=1, subject=adapter))
    refers("positive", q_digest, [row(revision=ref), later(corrects=ref)], out_entry(**paid_entry))
    refers("unresolved", q_twice, [row(revision=ref), row(revision=ref, unit="unit-3"), elsewhere],
           out_entry(useful=2, funders=1, net="60"), out_entry(unknown=1, subject=second))
    refers("unresolved", q_twice, [row(revision=ref), row(revision=ref, subject=second, unit="unit-2"), later(corrects=ref)],
           out_entry(unknown=1), out_entry(**paid_entry, subject=second))
    refers("unresolved", q_digest, [row(revision=ref, observer="obs:b"), elsewhere], out_entry(unknown=1, subject=second))
    refers("unresolved", q_digest, [row(revision=ref, observed=NOW + 1), elsewhere, row()],
           out_entry(**paid_entry), out_entry(unknown=1, subject=second))
    for name in ("sha256:" + "A" * 64, "sha256:" + "a" * 63, "sha512:" + "a" * 64):
        refers("unresolved", q_local, [row(revision=name), row(subject=second, unit="unit-2", corrects=name)],
               out_entry(**paid_entry), out_entry(unknown=1, subject=second))

    # The start allocation is no customer (XD-037).
    q_start = "These accounts are never an independent funder, and a subject whose issuer is one of them has no independent paid support."
    start = ["SPEC_COMMONS_BOUNTY_POOL", "FOUNDER_CUSTODIAN_TREASURY", "UPSTREAM_SPEC_RIGHTS_POOL", "VERIFIER_AUDIT_POOL",
             *(f"worker_builtin_{n}" for n in range(8)), "HUMAN_CONTINUITY_ENDOWMENT"]
    cl_start = "PROFILE.md section 4, Accounts of the start"
    for account in start:
        add("negative", cl_start, q_start, [row(funder=account)], expect={"status": "ok", "value": [out_entry(useful=1)]}, regression="XD-037")
    for account in ("worker_builtin_3", "HUMAN_CONTINUITY_ENDOWMENT"):
        who = subj(issuer=account)
        add("negative", cl_start, q_start, [row(subject=who)], expect={"status": "ok", "value": [out_entry(useful=1, subject=who)]}, regression="XD-037")
    for account in ("worker_builtin_8", "founder_custodian_treasury"):
        add("positive", cl_start, "The names are fixed", [row(funder=account)],
            expect={"status": "ok", "value": [out_entry(**paid_entry)]}, regression="XD-037")

    # An observer that misses a part of the unit passes no row (XD-038).
    for member in ("authority", "operation", "unit", "series"):
        add("negative", cl_if, "An observer that misses one of them holds the amount and passes no row. An empty one is `MALFORMED`.",
            [row(), row(**{member: ""})], expect={"status": "refused", "class": ["MALFORMED"]}, regression="XD-038")

    # --- XD-046: Row values not named by the interface for each member, and censored outcome ---
    q_row_rule = "It has exactly the members of this table. Every text in it, except `net`, is an identifier under the rule of the profile, and every number follows the number rule. `role`, `outcome` and `funding` have no other values than those named. Everything else is `MALFORMED`:"
    q_censored = "`useful`, `adverse`, `unknown` or `censored`. A censored outcome counts as unknown"
    add("unresolved", cl_if, q_censored, [row(outcome="censored", net="50")],
        expect={"status": "ok", "value": [out_entry(unknown=1, funders=0, net="0")]}, regression="XD-046")
    add("unresolved", cl_if, q_censored, [row(outcome="useful", net="50"), later(outcome="censored", net="50")],
        expect={"status": "ok", "value": [out_entry(unknown=1, funders=0, net="0")]}, regression="XD-046")
    add("negative", cl_if, q_censored, [row(outcome="censored", expires=NOW)],
        expect={"status": "ok", "value": [out_entry(expired=1, funders=0, net="0")]}, regression="XD-046")

    bad_rows = [
        row(subject=subj(role="oracle")),
        row(subject=subj(issuer="demo service")),
        row(subject=subj(capability="")),
        row(subject=subj(release="v1\u00e9")),
        row(subject=subj(basis="b" * 257)),
        row(subject=subj() | {"extra": "x"}),
        row(subject={k: v for k, v in subj().items() if k != "basis"}),
        row(observer="obs a"),
        row(scope="scope\u00e9"),
        row(authority="auth 1"),
        row(operation="op 1"),
        row(unit="unit 1"),
        row(series="KNC GENESIS"),
        row(revision="rev 1"),
        row(corrects="rev\u00e9"),
        row(observed=-1),
        row(observed=9007199254740992),
        row(observed=True),
        row(mature=-1),
        row(expires=9007199254740992),
        row(outcome="failed"),
        row(independent="true"),
        row(disputed=0),
        row(payment_disputed=1),
        row(funding="grant"),
        row(funder=""),
        row(funder="funder 1"),
        row(final=None),
        row() | {"extra": "nope"},
        {k: v for k, v in row().items() if k != "final"},
    ]
    for bad_r in bad_rows:
        add("negative", cl_if, q_row_rule, [bad_r],
            expect={"status": "refused", "class": ["MALFORMED"]}, regression="XD-046")

    # --- XD-047 & XD-049: Rows as raw JSON text (-0, fraction, duplicate member, lone surrogate, trailing, BOM) ---
    q_evd_raw = "`observer`, `scope`, `now`, and `rows` or `raw`: JSON text of the rows"
    q_read_evd = "A record is JSON in UTF-8. Text that is not valid UTF-8, a byte order mark at the start, an escape for one half of a surrogate pair, a duplicate member name at any depth, arrays and objects nested more than 64 deep, a number outside the rule below and trailing data MUST be refused."
    cl_read = "PROFILE.md section 2, Canonical form and signature"

    def add_raw(kind, clause, quote, raw_text, expect, regression):
        nonlocal n
        n += 1
        c.append(case(f"EVD-{n:03d}", kind, clause, quote, "evidence.assess",
                      {"observer": "obs:a", "scope": "scope:1", "now": NOW, "raw": raw_text},
                      expect, regression=regression))

    base_rows_raw = raw_json([row()])
    add_raw("positive", cl_if, q_evd_raw, base_rows_raw,
            {"status": "ok", "value": [out_entry(useful=1, funders=1, net="30")]}, "XD-047")
    add_raw("negative", cl_read, q_read_evd,
            base_rows_raw.replace(f'"observed":{NOW - 500}', '"observed":-0'),
            {"status": "refused", "class": ["MALFORMED"]}, "XD-047")
    add_raw("negative", cl_read, q_read_evd,
            base_rows_raw.replace(f'"observed":{NOW - 500}', f'"observed":{NOW - 500}.0'),
            {"status": "refused", "class": ["MALFORMED"]}, "XD-047")
    add_raw("negative", cl_read, q_read_evd,
            base_rows_raw.replace(f'"observed":{NOW - 500}', '"observed":1.5'),
            {"status": "refused", "class": ["MALFORMED"]}, "XD-047")
    add_raw("negative", cl_read, q_read_evd,
            base_rows_raw.replace('"final":true', '"final":true,"final":true'),
            {"status": "refused", "class": ["MALFORMED"]}, "XD-047")
    add_raw("negative", cl_read, q_read_evd,
            base_rows_raw.replace('"rev-1"', '"\\ud800"'),
            {"status": "refused", "class": ["MALFORMED"]}, "XD-047")
    add_raw("negative", cl_read, q_read_evd,
            base_rows_raw + " []",
            {"status": "refused", "class": ["MALFORMED"]}, "XD-047")
    add_raw("negative", cl_read, q_read_evd,
            "\ufeff" + base_rows_raw,
            {"status": "refused", "class": ["MALFORMED"]}, "XD-049")

    return c


# ---------------------------------------------------------------------------
# 6. cases.json
# ---------------------------------------------------------------------------
def build_cases():
    with VECTORS_PATH.open("r", encoding="utf-8") as fh:
        vectors = json.load(fh)

    c = []
    n = 0

    def add(kind, clause, quote, slug, facts, expect=None, open_text=None, allow=None, regression=None):
        nonlocal n
        n += 1
        c.append(case(f"CAS-{n:03d}", kind, clause, quote, "case.evaluate",
                      {"slug": slug, "facts": facts}, expect, open_text, allow, regression))

    cl_conf = "CONFORMANCE.md, Comparison rule"
    q_type = 'Only the fields listed under `required` are observations. Any other field, or a value of another JSON type than the expected one, MUST be refused as malformed. Numbers are integers from 0 to 9007199254740991. `true` is not 1, and `"800"` is not 800. An empty text is malformed.'
    q_miss = "A field that is absent or `null` is missing. It is never zero, false or empty."
    q_contra = "One established field that differs from the expected value gives `CONTRADICTION`, also when others are missing. No later fact can repair it."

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

    # CAS-028..CAS-031 (OP-23 settled): wrong types refused as MALFORMED.
    pay_true_vs_1 = dict(vectors["payment"]["examples"]["MATCH"])
    pay_true_vs_1["debits_through_retry"] = True
    add("negative", cl_conf, q_type, "payment", pay_true_vs_1,
        expect={"status": "refused", "class": ["MALFORMED"]})

    stand_1_vs_true = dict(vectors["standing"]["examples"]["MATCH"])
    stand_1_vs_true["grant_live"] = 1
    add("negative", cl_conf, q_type, "standing", stand_1_vs_true,
        expect={"status": "refused", "class": ["MALFORMED"]})

    stand_str_vs_int = dict(vectors["standing"]["examples"]["MATCH"])
    stand_str_vs_int["ceiling_at_commit"] = "800"
    add("negative", cl_conf, q_type, "standing", stand_str_vs_int,
        expect={"status": "refused", "class": ["MALFORMED"]})

    stand_false_vs_0 = dict(vectors["standing"]["examples"]["MATCH"])
    stand_false_vs_0["postings_at_commit"] = False
    add("negative", cl_conf, q_type, "standing", stand_false_vs_0,
        expect={"status": "refused", "class": ["MALFORMED"]})

    # CAS-032 (OP-24 settled): missing key is a missing fact -> INCONCLUSIVE.
    stand_missing = dict(vectors["standing"]["examples"]["MATCH"])
    del stand_missing["reason"]
    add("unresolved", cl_conf, q_miss, "standing", stand_missing,
        expect={"status": "ok", "value": {"result": "INCONCLUSIVE"}})

    # CAS-033 (OP-24 settled): extra key refused as MALFORMED.
    stand_extra = dict(vectors["standing"]["examples"]["MATCH"])
    stand_extra["extra_field"] = "unexpected"
    add("negative", cl_conf, q_type, "standing", stand_extra,
        expect={"status": "refused", "class": ["MALFORMED"]})

    # CAS-034 (OP-25 settled + XD-005): contradiction + null -> CONTRADICTION.
    stand_both = dict(vectors["standing"]["examples"]["CONTRADICTION"])
    stand_both["enforcement"] = None
    add("negative", cl_conf, q_contra, "standing", stand_both,
        expect={"status": "ok", "value": {"result": "CONTRADICTION"}},
        regression="XD-005")

    # CAS-035 (OP-26 settled): unknown slug refused as UNSUPPORTED.
    add("negative", cl_conf,
        "A name that is not in the list of cases MUST be refused as unsupported, whatever the object holds.",
        "unknown-case", {},
        expect={"status": "refused", "class": ["UNSUPPORTED"]})

    # --- New cases (CAS-036..CAS-039) ---
    # CAS-036 (XD-005): contradiction + omitted key -> CONTRADICTION.
    stand_both_omit = dict(vectors["standing"]["examples"]["CONTRADICTION"])
    del stand_both_omit["enforcement"]
    add("negative", cl_conf, q_contra, "standing", stand_both_omit,
        expect={"status": "ok", "value": {"result": "CONTRADICTION"}},
        regression="XD-005")

    # CAS-037: empty string is malformed.
    stand_empty = dict(vectors["standing"]["examples"]["MATCH"])
    stand_empty["reason"] = ""
    add("negative", cl_conf, q_type, "standing", stand_empty,
        expect={"status": "refused", "class": ["MALFORMED"]})

    # CAS-038: negative integer is malformed.
    stand_neg = dict(vectors["standing"]["examples"]["MATCH"])
    stand_neg["ceiling_at_commit"] = -1
    add("negative", cl_conf, q_type, "standing", stand_neg,
        expect={"status": "refused", "class": ["MALFORMED"]})

    # CAS-039: integer above 9007199254740991 is malformed.
    stand_big = dict(vectors["standing"]["examples"]["MATCH"])
    stand_big["ceiling_at_commit"] = 9007199254740992
    add("negative", cl_conf, q_type, "standing", stand_big,
        expect={"status": "refused", "class": ["MALFORMED"]})

    # Text that holds only a space is text, and it differs (XD-029).
    stand_space = dict(vectors["standing"]["examples"]["MATCH"])
    stand_space["reason"] = " "
    add("negative", cl_conf, q_contra, "standing", stand_space,
        expect={"status": "ok", "value": {"result": "CONTRADICTION"}},
        regression="XD-029")

    # --- XD-047 & XD-049: Facts as raw JSON text (-0, fraction, duplicate member, lone surrogate, trailing, BOM) and unknown case name ---
    q_cas_read = "The object is read with the [rules for reading](PROFILE.md#canonical-form-and-signature) of the profile. A name that is not in the list of cases MUST be refused as unsupported, whatever the object holds."

    def add_raw_case(kind, clause, quote, slug, raw_text, expect, regression):
        nonlocal n
        n += 1
        c.append(case(f"CAS-{n:03d}", kind, clause, quote, "case.evaluate",
                      {"slug": slug, "raw": raw_text}, expect, regression=regression))

    stand_raw = raw_json(vectors["standing"]["examples"]["MATCH"])
    add_raw_case("positive", cl_conf, q_cas_read, "standing", stand_raw,
                 {"status": "ok", "value": {"result": "MATCH"}}, "XD-047")
    add_raw_case("negative", cl_conf, q_cas_read, "standing",
                 stand_raw.replace('"postings_at_commit":0', '"postings_at_commit":-0'),
                 {"status": "refused", "class": ["MALFORMED"]}, "XD-047")
    add_raw_case("negative", cl_conf, q_cas_read, "standing",
                 stand_raw.replace('"ceiling_at_commit":800', '"ceiling_at_commit":800.0'),
                 {"status": "refused", "class": ["MALFORMED"]}, "XD-047")
    add_raw_case("negative", cl_conf, q_cas_read, "standing",
                 stand_raw.replace('"ceiling_at_commit":800', '"ceiling_at_commit":800.5'),
                 {"status": "refused", "class": ["MALFORMED"]}, "XD-047")
    add_raw_case("negative", cl_conf, q_cas_read, "standing",
                 stand_raw.replace('"grant_live":true', '"grant_live":true,"grant_live":true'),
                 {"status": "refused", "class": ["MALFORMED"]}, "XD-047")
    add_raw_case("negative", cl_conf, q_cas_read, "standing",
                 stand_raw.replace('"OVER_CEILING"', '"\\ud800"'),
                 {"status": "refused", "class": ["MALFORMED"]}, "XD-047")
    add_raw_case("negative", cl_conf, q_cas_read, "standing",
                 stand_raw + " {}",
                 {"status": "refused", "class": ["MALFORMED"]}, "XD-047")
    add_raw_case("negative", cl_conf, q_cas_read, "no-such-case", "{}",
                 {"status": "refused", "class": ["UNSUPPORTED"]}, "XD-047")
    add_raw_case("negative", cl_conf, q_cas_read, "standing",
                 "\ufeff" + stand_raw,
                 {"status": "refused", "class": ["MALFORMED"]}, "XD-049")
    # --- XD-051: An unknown name comes first, also without an object or with one that cannot be read ---
    n += 1
    c.append(case(f"CAS-{n:03d}", "negative", cl_conf, q_cas_read, "case.evaluate", {"slug": "no-such-case"},
                  {"status": "refused", "class": ["UNSUPPORTED"]}, regression="XD-051"))
    add_raw_case("negative", cl_conf, q_cas_read, "no-such-case", "{} {}",
                 {"status": "refused", "class": ["UNSUPPORTED"]}, "XD-051")

    return c


# ---------------------------------------------------------------------------
# 7. basis.json (published portable evidentiary basis vectors, section 4)
# ---------------------------------------------------------------------------
def build_basis():
    def compute_basis(offer, selected_rail):
        stripped = {k: v for k, v in offer.items() if k not in ("sequence", "expires")}
        if selected_rail is None:
            rail_obj = None
        else:
            rail_obj = {
                "rail_id": selected_rail["rail_id"],
                "asset_id": selected_rail["asset_id"],
                "exponent": selected_rail["exponent"],
                "proof_policy": selected_rail["proof_policy"],
                "finality": selected_rail["finality"],
            }
        canonical_payload = jcs_serialize([stripped, rail_obj])
        raw_bytes = b"WWAP-SERVICE/0.1/basis\x00" + canonical_payload.encode("utf-8")
        digest = "sha256:" + hashlib.sha256(raw_bytes).hexdigest()
        return rail_obj, canonical_payload, raw_bytes.hex(), digest

    paid_offer = base_offer()
    rail5, paid_canon, paid_hex, paid_basis = compute_basis(paid_offer, paid_offer["rails"][0])

    free_offer = base_offer(rails=[])
    _, free_canon, free_hex, free_basis = compute_basis(free_offer, None)

    clause = "PROFILE.md section 4, Evidence scope"
    quote = (
        "Its portable reference is `sha256:` and the lowercase hexadecimal SHA-256 of the ASCII text "
        "`WWAP-SERVICE/0.1/basis`, one zero byte, and the canonical form of the array "
        "`[offer without sequence and expires, rail]`, where `rail` is an object with the five members or `null`."
    )
    return {
        "schema": "WWAA-IMPL-BASIS-VECTORS/0.1",
        "profile": PROFILE,
        "clause": clause,
        "quote": quote,
        "vectors": [
            {
                "id": "BAS-001",
                "description": "Paid service offer from PROFILE.md section 2 with its KNC-GENESIS clearing rail.",
                "clause": clause,
                "quote": quote,
                "input": {
                    "offer": paid_offer,
                    "rail": rail5,
                },
                "canonical_payload": paid_canon,
                "bytes_hex": paid_hex,
                "basis": paid_basis,
            },
            {
                "id": "BAS-002",
                "description": "Free service offer (empty rails list) with null selected rail.",
                "clause": clause,
                "quote": quote,
                "input": {
                    "offer": free_offer,
                    "rail": None,
                },
                "canonical_payload": free_canon,
                "bytes_hex": free_hex,
                "basis": free_basis,
            },
        ],
    }


# ---------------------------------------------------------------------------
# Quote and case verification
# ---------------------------------------------------------------------------
def resolve_doc_for_clause(clause):
    for prefix, path in SOURCE_DOCS.items():
        if clause.startswith(prefix):
            return prefix, path
    raise ValueError(f"Clause does not start with a known document name: {clause!r}")


def verify_all(files, basis_doc):
    doc_cache = {}

    def get_text(prefix, path):
        if prefix not in doc_cache:
            doc_cache[prefix] = path.read_text(encoding="utf-8")
        return doc_cache[prefix]

    seen_ids = set()
    reg_re = re.compile(r"^XD-\d{3}$")
    quote_count = 0

    for fname, cases, _extra in files:
        for item in cases:
            cid = item["id"]
            assert cid not in seen_ids, f"Duplicate case id: {cid}"
            seen_ids.add(cid)
            assert item["kind"] in ("positive", "negative", "unresolved"), f"Bad kind in {cid}"
            if "regression" in item:
                assert isinstance(item["regression"], str) and reg_re.match(item["regression"]), (
                    f"Bad regression tag in {cid}: {item['regression']!r}"
                )
            has_open = "open" in item
            has_expect = "expect" in item
            assert has_open != has_expect, f"{cid}: must have exactly one of expect or open"
            if has_open:
                assert isinstance(item.get("allow"), list) and len(item["allow"]) >= 2, f"{cid}: bad allow"
            prefix, path = resolve_doc_for_clause(item["clause"])
            text = get_text(prefix, path)
            quote = item["quote"]
            assert isinstance(quote, str) and len(quote) > 0, f"{cid}: empty quote"
            assert quote in text, (
                f"{cid} ({fname}): quote not found verbatim in {prefix}:\n  clause={item['clause']!r}\n  quote={quote!r}"
            )
            quote_count += 1

    # Verify basis.json quotes too.
    for vec in [basis_doc] + basis_doc["vectors"]:
        prefix, path = resolve_doc_for_clause(vec["clause"])
        text = get_text(prefix, path)
        assert vec["quote"] in text, f"basis.json quote not found verbatim in {prefix}: {vec['quote']!r}"
        quote_count += 1

    return quote_count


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


# Cases that hold a confirmed difference between two programs. The report names each XD number.
DISCREPANCIES = {
    "XD-006": "OFF-021 OFF-154",
    "XD-007": "DIR-014 DIR-075 DIR-076",
    "XD-008": "OFF-130",
    "XD-009": "CAN-009 CAN-010 CAN-011 CAN-012 CAN-013 CAN-021 OFF-179",
    "XD-010": "CAS-028 CAS-029 CAS-030 CAS-031 CAS-033",
    "XD-011": "EVD-046",
    "XD-012": "OFF-183 SIG-053",
    "XD-013": "EVD-012 EVD-013 EVD-014 EVD-040 EVD-041 EVD-042 EVD-045",
    "XD-014": "CAS-035",
}


def tag(files):
    cases = {item["id"]: item for _, group, _ in files for item in group}
    for number, names in DISCREPANCIES.items():
        for name in names.split():
            if "regression" in cases[name]:
                raise ValueError(f"{name} has two discrepancies")
            cases[name]["regression"] = number


def main():
    global HERE
    if sys.argv[1:] == ["--check"]:
        checked_in = HERE
        with tempfile.TemporaryDirectory() as folder:
            HERE = Path(folder)
            build()
            stale = [p.name for p in HERE.iterdir() if p.read_bytes() != (checked_in / p.name).read_bytes()]
        if stale:
            sys.exit("Stale fixtures: " + ", ".join(sorted(stale)))
        return
    if sys.argv[1:]:
        sys.exit("usage: make.py [--check]")
    build()


def build():
    verify_rfc8032_keys()
    sig_cases, rfc_vectors = build_signature()
    files = [
        ("canonical.json", build_canonical(), None),
        ("offer.json", build_offer(), None),
        ("signature.json", sig_cases, {"rfc8032_known_answers": rfc_vectors}),
        ("directory.json", build_directory(), None),
        ("evidence.json", build_evidence(), None),
        ("cases.json", build_cases(), None),
    ]
    tag(files)
    basis_doc = build_basis()
    quote_count = verify_all(files, basis_doc)

    total = 0
    total_open = 0
    total_reg = 0
    for name, cases, extra in files:
        write_fixture(name, cases, extra)
        by_kind = {"positive": 0, "negative": 0, "unresolved": 0}
        n_open = 0
        n_reg = 0
        for item in cases:
            by_kind[item["kind"]] += 1
            if "open" in item:
                n_open += 1
            if "regression" in item:
                n_reg += 1
        total += len(cases)
        total_open += n_open
        total_reg += n_reg
        print(f"{name:16s} total={len(cases):3d}  pos={by_kind['positive']:2d}  neg={by_kind['negative']:2d}  unres={by_kind['unresolved']:2d}  open={n_open:2d}  reg={n_reg:2d}")

    basis_path = HERE / "basis.json"
    with basis_path.open("w", encoding="utf-8") as fh:
        json.dump(basis_doc, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    print(f"{'basis.json':16s} vectors={len(basis_doc['vectors'])}")
    print(f"{'TOTAL':16s} total={total:3d}  open={total_open:2d}  reg={total_reg:2d}  quotes_verified={quote_count}")


if __name__ == "__main__":
    main()
