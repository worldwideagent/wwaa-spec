#!/usr/bin/env python3
"""Give two or more programs the same generated inputs and report where they disagree.

The fixtures have expected outcomes, and builders know them. These inputs come from a seed and
nobody has seen them. There is no expected outcome: a disagreement says that at least one program
or the text is wrong, never which one. Agreement proves nothing about a fault that all share.

    python3 runners/differential.py --impl NAME=COMMAND --impl NAME=COMMAND [--seed 1] [--count 2000]

Standard library only. The exit code is 1 when programs disagree or one does not answer.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fixtures"))
from make import jcs_serialize, nine_keys, ed25519_sign, signing_input_bytes  # noqa: E402
from run import (ImplProcess, compare_two_responses, final_clock, final_trust, handover_checks,
                 has_trust_step, pad_after_brace, parse_impl_arg, restart_baseline_steps,
                 trim_long, validate_handover_state)  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
KEYS = json.loads((HERE / "fixtures/KEYS.json").read_text(encoding="utf-8"))["keys"]
WHO = {"demo:service": "service_a", "demo:settlement": "settlement_a",
       "demo:service-b": "service_b", "demo:settlement-b": "other_a"}
CAP, PAY = "temporal-standing.examine", "settlement.clearing"
OPERATIONS = ["reserve", "status", "reconcile", "refund"]
NOW = 1_900_000_000
_NINE = None


def get_nine():
    global _NINE
    if _NINE is None:
        _NINE = nine_keys()  # one signature more than a reader has to keep
    return _NINE
START = ["SPEC_COMMONS_BOUNTY_POOL", "FOUNDER_CUSTODIAN_TREASURY", "worker_builtin_0", "worker_builtin_7", "worker_builtin_8",
         "HUMAN_CONTINUITY_ENDOWMENT", "UPSTREAM_SPEC_RIGHTS_POOL", "VERIFIER_AUDIT_POOL"]
DIGESTS = ["sha256:" + c * 64 for c in "abA"]
TEXTS = ["", " x", "x ", "x\t", "a b", "a" * 256, "a" * 257, "\u00e4", "\ud7ff", "a\u0000b", "\U0001f600", "null",
         "é", "a\u200bb", "a\u00a0", "\ufeffa", "x\n", 7, None, True, ["x"]]
NUMBERS = [0, 1, 2, 18, 19, 2**53 - 1, 2**53, -1, True, None, "1", 1.5]
URLS = [
    "https://a.example", "https://a.example/", "https://a.example:443/x", "https://a.example:0/x", "https://a.example:/x",
    "https://a.example:65536/x", "https://a.example:99999", "http://a.example", "HTTPS://a.example", "https://",
    "https:///x", "https://u@a.example", "https://a.example/x?y", "https://a.example/#z", "https://a.example/%41",
    "https://a%2eexample/x", "https://a.example/\\x", "https://[::1]/x", "https://[::1", "https://a.example/ä",
    "https://a.example/a b", "https://a.example/@x", "https://1.2.3.4/x", "https://a_b.example/x", "https://a..example/x",
    "https://.example/x", "https://A.Example/x", "https://a.example:08/x", "https://a.example:+8/x", "https://-a.example/x",
    "https://a!b.example/x", "https://a~b.example/x", "https://a$b.example/x", "https://a,b.example/x",
    "https://[2001:db8::1]:443/x", "https://[2001:db8::1]:0443/x", "https://[fe80::1%25eth0]/x",
    "https://[fe80::1%eth0]/x", "https://[::ffff:192.0.2.1]/x", "https://[]/x", "https://[not-ipv6]/x",
    "https://a.example:0443/x", "https://a.example:00/x", "https://a.example/%20", "https://a.example/%2f",
    "https://a.example/%2F", "https://a.example/%", "https://a.example/%2", "https://a.example/%2g",
    "https://a.example/%ZZ",
]
PROFILES = [
    "WWAP-SERVICE/0.2", "WWAP-SERVICE/1", "WWAP-SERVICE/2", "WWAP-SERVICE/00.1", "WWAP-SERVICE/0.1.0",
    "WWAP-SERVICE/0.2-draft", "WWAP-SERVICE/.1", "WWAP-SERVICE/1.", "WWAP-SERVICE/1..2",
    "WWAP-SERVICE/", "WWAP-SERVICE/0.1 ", "wwap-service/0.1", "OTHER/0.1", "WWAP-SERVICE/0.10", "", None,
]
RAW = [  # changes to the JSON text itself: (old, new)
    ('"sequence": 1', '"sequence": 1.0'), ('"sequence": 1', '"sequence": 1e0'), ('"sequence": 1', '"sequence": 01'),
    ('"sequence": 1', '"sequence": -1'), ('"sequence": 1', '"sequence": 1, "sequence": 1'), ('"exponent": 2', '"exponent": -0'),
    ('"sponsored": false', '"sponsored": False'), ('"issuer"', '"\\u0069ssuer"'), ('"demo"', '"\\u0064emo"'),
    ('"demo"', '"\\ud800"'), ('"demo"', '"de\\/mo"'), ("}", "}\n"), ("{", " \t\r\n{"), ("{", "\ufeff{"), ("{", "[{"),
    ('"demo"', "'demo'"), ('"terms"', '"terms" '), (', "', ',\n\n"'), ('"demo"', '"de\tmo"'), ('"sequence": 1', '"sequence": 1E400')]


def jcs_careless(val):
    """Serialize JSON in RFC 8785 key order while permitting floats and out-of-range integers."""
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
        return jcs_serialize(val)
    if isinstance(val, list):
        return "[" + ",".join(jcs_careless(x) for x in val) + "]"
    if isinstance(val, dict):
        items = sorted(val.items(), key=lambda kv: kv[0].encode("utf-16-be"))
        return "{" + ",".join(jcs_serialize(k) + ":" + jcs_careless(v) for k, v in items) + "}"
    raise TypeError(type(val))


def nested_json(rng, depth=None):
    """Generate nested arrays, objects or mixed containers around 64 levels."""
    d = depth if depth is not None else rng.choice([63, 64, 65, 66])
    shape = rng.choice(["array", "object", "mixed"])
    empty = rng.random() < 0.5
    if shape == "array":
        inner = "" if empty else "1"
        return "[" * d + inner + "]" * d
    if shape == "object":
        inner = "{}" if empty else '{"a":1}'
        return '{"a":' * (d - 1) + inner + "}" * (d - 1)
    parts = []
    closers = []
    for level in range(d - 1):
        if level % 2 == 0:
            parts.append('{"a":')
            closers.append("}")
        else:
            parts.append("[")
            closers.append("]")
    if (d - 1) % 2 == 0:
        inner = "{}" if empty else '{"a":1}'
    else:
        inner = "[]" if empty else "[1]"
    return "".join(parts) + inner + "".join(reversed(closers))


def maybe_pad_limit(rng, raw):
    """Rarely pad a JSON object to around the 1 MiB record text limit."""
    if rng.random() < 0.004 and "{" in raw and len(raw.encode("utf-8")) < 1048576:
        return pad_after_brace(raw, rng.choice([1048576, 1048577]))
    return raw


def mutate_raw_text(rng, raw):
    """Apply raw JSON text mutations (-0, fraction, duplicate member, lone surrogate, trailing, BOM)."""
    kind = rng.randrange(7)
    if kind == 0:
        return raw.replace(":0", ":-0", 1) if ":0" in raw else raw.replace(": 0", ": -0", 1)
    if kind == 1:
        for tok in (":1", ": 1", ":800", ": 800"):
            if tok in raw:
                return raw.replace(tok, tok + ".5", 1)
        return raw.replace("0", "0.0", 1)
    if kind == 2:
        idx = raw.rfind("}")
        if idx > 0:
            return raw[:idx] + ',"dup":1,"dup":2}' + raw[idx + 1:]
        return raw
    if kind == 3:
        idx = raw.find('"')
        if idx >= 0:
            end = raw.find('"', idx + 1)
            if end > idx:
                return raw[:idx + 1] + "\\ud800" + raw[end:]
        return raw
    if kind == 4:
        return raw + " {}"
    if kind == 5:
        return "\ufeff" + raw
    return raw


def offer(rng, issuer, sequence, wild=False):
    role = "settlement" if "settlement" in issuer else rng.choice(["service", "service", "adapter"])
    rails = []
    for n in range(rng.choice([1, 1, 1, 2]) if role == "settlement" else rng.choice([0, 1, 1, 2])):
        asset, exponent = rng.choice([("KNC-GENESIS", 6), ("KNC-GENESIS", 6), ("EUR", 2)])
        rails.append({"rail_id": rng.choice(["clearing", "clearing", "sepa"]), "asset_id": asset, "exponent": exponent,
                      "proof_policy": "book-v1", "finality": rng.choice(["booked", "booked", "final"]),
                      "operations": rng.sample(OPERATIONS, rng.choice([2, 3, 4, 4])),
                      "allowed_issuers": [] if role == "settlement" else
                      rng.sample(["demo:settlement", "demo:settlement-b"], rng.choice([1, 1, 2]))})
    body = {"profile": "WWAP-SERVICE/0.1", "issuer": issuer, "role": role, "capability": PAY if role == "settlement" else CAP,
            "release": rng.choice(["v1", "v1", "v2"]), "audience": "demo", "sequence": sequence,
            "expires": NOW + rng.choice([-1, 0, 1, 500, 500, 500, 5000]), "transport": "HTTPS",
            "endpoint": f"https://{role}.example/api", "terms": rng.choice(["t1", "t1", "t2"]), "proof": "p1",
            "effect": "settle" if role == "settlement" else rng.choice(["observe", "observe", "execute"]),
            "sponsored": rng.random() < .15, "rails": rails}
    if rng.random() < .12:
        body = {k: body[k] for k in ("profile", "issuer", "role", "capability", "audience", "sequence")} | {"withdrawn": True}
    return damage(rng, body) if wild else body


def damage(rng, body):
    """Change one thing. Often the record stays valid."""
    kind = rng.randrange(7)
    target = body
    if kind in (1, 2) and body.get("rails"):
        target = rng.choice(body["rails"])
    name = rng.choice(sorted(target))
    if kind == 0:
        del target[name]
    elif kind == 1:
        target[rng.choice(["extra", "signature", "withdrawn", "service_catalog"])] = rng.choice([True, False, "x", None])
    elif kind in (2, 3):
        if "endpoint" in target and rng.random() < .35:
            name = "endpoint"
        old = target[name]
        pool = URLS if name == "endpoint" else NUMBERS if type(old) is int else [True, False, None, 0, "false"] if type(old) is bool else \
            [[], None, ["status"], ["status", "status"], ["status", "reconcile", ""], old + old, {}, ["demo:settlement"]] if type(old) is list else TEXTS
        target[name] = rng.choice(pool)
    elif kind == 4:
        target["profile"] = rng.choice(PROFILES)
    elif kind == 5 and body.get("rails"):
        body["rails"] = body["rails"] * rng.choice([2, 17])
    else:
        body["sequence"] = rng.choice(NUMBERS)
    return body


def text(rng, body, wild):
    if wild and rng.random() < .04:
        return nested_json(rng)
    raw = json.dumps(body, ensure_ascii=rng.random() < .5)
    if wild and rng.random() < .4:
        old, new = rng.choice(RAW)
        raw = raw.replace(old, new, 1)
    return maybe_pad_limit(rng, raw)


def trust(rng):
    out = []
    for issuer, key in WHO.items():
        if rng.random() < .97:
            roles = ["settlement"] if "settlement" in issuer else ["service", "adapter"]
            entry = {"issuer": issuer, "public_key": KEYS[key]["public_key"], "roles": roles, "audiences": ["demo"]}
            if rng.random() < .2:
                entry["capabilities"] = rng.choice([[CAP], [PAY], [CAP, PAY], ["other.cap"], []])
            out.append(entry)
    return out


def signed(rng, body, programs, wild):
    """Let one of the programs sign. Both must accept or refuse to sign, and agree on the signature."""
    issuer = body.get("issuer")
    key = WHO.get(issuer if type(issuer) is str else "", "service_a")
    if rng.random() < .04:
        key = rng.choice(list(WHO.values()))
    ok, answer = rng.choice(programs).call("offer.sign", {"raw": json.dumps(body), "secret_key": KEYS[key]["seed"]})
    if not ok or answer["status"] != "ok":
        return None
    record = answer["value"]["record"]
    if wild and rng.random() < .3:
        old, new = rng.choice(RAW)
        record = record.replace(old.replace(": ", ":"), new.replace(": ", ":"), 1)
    if rng.random() < .2:
        record = json.dumps(json.loads(record), indent=1) if json_ok(record) else record
    return maybe_pad_limit(rng, record)


def presigned(rng, body):
    """A signature over a record that no program would sign: too large, damaged, bad numbers or another version."""
    roll = rng.random()
    if roll < .2:
        body = body | {"extra": "x" * 131072}
    elif roll < .45:
        prof = rng.choice([p for p in PROFILES if isinstance(p, str)])
        body = body | {"profile": prof}
        if rng.random() < .35:
            body = body | {"extra": rng.choice([None, 1.5, -1, 2**53, {"nested": [1, 1.5]}, {"nested": None}])}
        if rng.random() < .2:
            body = {"profile": prof, "other": 1}
    elif roll < .65:
        bad_num = rng.choice([-1, 1.5, 2**53])
        if "expires" in body:
            body = body | {"expires": bad_num}
        else:
            body = body | {"sequence": bad_num}
    elif roll < .72:
        body = body | {"profile": "WWAP-SERVICE/0.2", "extra": json.loads(nested_json(rng, rng.choice([63, 64])))}
    seed = KEYS[WHO.get(str(body.get("issuer")), "service_a")]["seed"]
    try:
        prof_s = body["profile"]
        if not isinstance(prof_s, str):
            return None
        raw_body = jcs_careless(body)
        sig_in = (prof_s + "\x00").encode("ascii") + raw_body.encode("utf-8")
        signature = ed25519_sign(seed, sig_in)[1]
    except (KeyError, TypeError, ValueError, AttributeError, UnicodeEncodeError):
        return None
    if rng.random() > .75:
        signature = rng.choice(["00" * 64, "00", " ", "xyz", "", "SYNTHETIC-PLACEHOLDER", "\u00e9", signature.upper(), signature + " ", None, 1])
    rec = jcs_careless(body | {"signature": signature})
    if rng.random() < .15 and '"expires":' in rec:
        rec = rec.replace('"expires":' + str(body.get("expires")), '"expires":-0', 1)
    return maybe_pad_limit(rng, rec)


def retire_steps(rng):
    """Build a trust-step retirement scenario before and/or after restart, followed by an older record."""
    issuer = "demo:service"
    body1 = offer(rng, issuer, 1)
    body1["role"] = "service"
    body1["capability"] = CAP
    body1["rails"] = []
    body1["expires"] = NOW + 500
    body1.pop("withdrawn", None)
    if rng.random() < .6:
        body2 = {"profile": "WWAP-SERVICE/0.1", "issuer": issuer, "role": "service",
                 "capability": CAP, "audience": "demo", "sequence": 2, "withdrawn": True}
    else:
        body2 = body1 | {"sequence": 2, "release": "v2"}
    rec1 = jcs_serialize(body1 | {"signature": ed25519_sign(KEYS["service_a"]["seed"], signing_input_bytes(body1))[1]})
    rec2 = jcs_serialize(body2 | {"signature": ed25519_sign(KEYS["other_a"]["seed"], signing_input_bytes(body2))[1]})
    entry_a = {"issuer": issuer, "public_key": KEYS["service_a"]["public_key"], "roles": ["service", "adapter"], "audiences": ["demo"]}
    entry_b = {"issuer": issuer, "public_key": KEYS["other_a"]["public_key"], "roles": ["service", "adapter"], "audiences": ["demo"]}
    steps = [{"ingest": rec1, "source": "a"}, {"ingest": rec2, "source": "b"}]
    if rng.random() < .5:
        steps.append({"restart": True})
    steps.append({"trust": [entry_a]})
    if rng.random() < .6:
        steps.append({"restart": True})
    steps.append({"ingest": rec1, "source": "a"})
    return steps, [entry_a, entry_b]


def accept_steps(rng):
    """A key signs a newer record before it is accepted. Its record is refused, then the key is accepted."""
    retired, (entry_a, entry_b) = retire_steps(rng)
    first, second = [step for step in retired if "ingest" in step][:2]
    steps = [first, second, {"trust": rng.choice([[entry_a, entry_b], [entry_b], [entry_b, entry_a, entry_a], [entry_a]])}]
    for step in ({"restart": True}, second, {"trust": [entry_a]}, {"all_sources": [first["ingest"], second["ingest"]]}):
        if rng.random() < .3:
            steps.append(step)
    return steps, [entry_a]


def witnessed(rng, programs):
    """One body with up to nine signatures, sometimes a newer one, and restarts."""
    body = offer(rng, "demo:service-b", rng.choice([1, 2]))
    steps = []
    for seed, _ in rng.sample(get_nine(), rng.choice([2, 8, 8])):
        ok, answer = rng.choice(programs).call("offer.sign", {"raw": json.dumps(body), "secret_key": seed})
        if ok and answer["status"] == "ok":
            steps.append({"ingest": answer["value"]["record"], "source": "a"})
    if rng.random() < .4:
        steps.insert(rng.randrange(len(steps) + 1), {"restart": True})
    return steps


def json_ok(raw):
    try:
        json.loads(raw)
        return True
    except ValueError:
        return False


def generated_record(rng, issuer="demo:service", sequence=1):
    body = offer(rng, issuer, sequence, wild=False)
    key = WHO[issuer]
    return jcs_serialize(body | {"signature": ed25519_sign(KEYS[key]["seed"], signing_input_bytes(body))[1]})


def key_entry(record, sequence):
    body = json.loads(record)
    return {name: body[name] for name in ("issuer", "role", "capability", "audience")} | {"sequence": sequence}


def initial_handover(rng):
    records = [generated_record(rng, rng.choice(["demo:service", "demo:service-b"]), rng.choice([1, 2]))
               for _ in range(rng.randrange(1, 4))]
    entries = [key_entry(record, json.loads(record)["sequence"]) for record in records]
    dropped = [dict(entry, sequence=entry["sequence"] + rng.choice([0, 1]))
               for entry in entries if rng.random() < .6]
    floors = [dict(entry, sequence=entry["sequence"] + rng.choice([0, 1, 2]))
              for entry in entries if rng.random() < .5]
    unreadable = rng.random() < .4
    if unreadable:
        records.append(rng.choice(["{", '{"a":1,"a":2}', "not JSON"]))
    return {"records": records, "refused": rng.random() < .5,
            "dropped": dropped, "floors": floors, "unreadable": unreadable}


def directory(rng, programs):
    steps = []
    for _ in range(rng.randrange(1, 9)):
        roll = rng.random()
        if roll < .06:
            steps.append({"restart": True})
        elif roll < .12:
            steps.append({"now": NOW + rng.choice([0, 1, 499, 500, 501])})
        elif roll < .18:
            records = [generated_record(rng, rng.choice(list(WHO)), rng.choice([1, 2, 3]))
                       for _ in range(rng.randrange(0, 5))]
            steps.append({"all_sources": records})
        elif roll < .23:
            steps.append({"trust": trust(rng) if rng.random() < .7 else []})
        else:
            record = signed(rng, offer(rng, rng.choice(list(WHO)), rng.choice([1, 1, 2, 2, 3]), rng.random() < .12), programs, rng.random() < .1)
            if rng.random() < .05:
                record = presigned(rng, offer(rng, rng.choice(list(WHO)), rng.choice([2, 3]), rng.random() < .3))
            if record:
                steps.append({"ingest": record, "source": rng.choice("ab")})
                if rng.random() < .1:
                    steps.append(dict(steps[-1], source="b"))
    trusted = trust(rng)
    if rng.random() < .12:
        r_steps, r_trust = retire_steps(rng)
        steps = r_steps + steps
        trusted = trusted + r_trust
    elif rng.random() < .1:
        steps, trusted = accept_steps(rng)
    if rng.random() < .06:
        place = rng.randrange(len(steps) + 1)
        steps[place:place] = witnessed(rng, programs)
        trusted += [{"issuer": "demo:service-b", "public_key": public, "roles": ["service", "adapter"], "audiences": ["demo"]}
                    for _, public in get_nine()]
        if rng.random() < .4:
            steps.append({"trust": trusted[:-8]})
    role = rng.choice(["service", "service", "service", "adapter", "settlement"])
    if rng.random() < .04:
        role = rng.choice(["oracle", "", "service "])
    query = {"role": role, "capability": PAY if role == "settlement" else CAP, "audience": rng.choice(["demo"] * 9 + ["other"])}
    ops32 = [f"op-{i}" for i in range(32)]
    ops33 = [f"op-{i}" for i in range(33)]
    iss32 = [f"demo:s-{i}" for i in range(32)]
    iss33 = [f"demo:s-{i}" for i in range(33)]
    for name, values in {
        "effect": ["observe", "execute", "settle", "delete"],
        "terms": ["t1", "t2", ""],
        "proof": ["p1", "p2", "p 1"],
        "release": ["v1", "v2"],
        "asset_id": ["KNC-GENESIS", "EUR"],
        "rail_id": ["clearing", "sepa"],
        "exponent": [0, 2, 6, 18, 19, -1],
        "proof_policy": ["book-v1", "book-v2", ""],
        "finality": ["booked", "final", ""],
        "operations": [["refund"], ["reserve"], ["status"], ["reserve", "refund"], ["status", "status"], [], ops32, ops33],
        "issuers": [["demo:service"], ["demo:service-b", "demo:settlement"], ["demo:service", "demo:service"], [], iss32, iss33],
        "settlers": [["demo:settlement"], ["demo:settlement-b"], ["demo:settlement", "demo:settlement"], [], iss32, iss33],
        "include_sponsored": [True, True, False],
        "paid": ["free", "paid", "maybe"],
    }.items():
        if rng.random() < .15:
            query[name] = rng.choice(values)
    if rng.random() < .03:
        query["scope"] = "internal"
    if rng.random() < .22:
        steps.insert(0, {"handover": initial_handover(rng)})
    return {"now": NOW, "trust": trusted, "steps": steps, "query": query}


CHANGES = [{"net": "0"}, {"net": "1"}, {"net": "31"}, {"outcome": "adverse"}, {"outcome": "unknown"}, {"outcome": "censored"}, {"independent": False}, {"independent": True},
           {"disputed": True}, {"disputed": False}, {"payment_disputed": True}, {"final": False}, {"final": True}, {"expires": NOW}, {"expires": NOW + 50},
           {"expires": NOW + 101}, {"observed": NOW - 100}, {"observed": NOW}, {"observed": NOW + 1}, {"mature": NOW - 50}, {"mature": NOW + 1},
           {"funder": "f1"}, {"funder": "demo:service"}, {"funding": "sponsored"}, {"funding": "independent_knc"}, {}]


def evidence(rng):
    rows = []
    for _ in range(rng.randrange(1, 9)):
        if rows and rng.random() < .3:  # an orderly correction of the newest row, with a change that may or may not be allowed
            row = json.loads(json.dumps(rows[-1]))
            row.update(corrects=row["revision"], revision=f"r{len(rows) + 10}")
            for change in rng.sample(CHANGES, rng.randrange(0, 3)):
                row.update(change)
            rows.append(row)
            continue
        issuer = rng.choice(["demo:service", "demo:service", "demo:service-b", "demo:settlement"])
        role = "settlement" if "settlement" in issuer else rng.choice(["service", "service", "adapter"])
        funding = rng.choice(["independent_knc"] * 5 + ["sponsored", "related", "free", "other"])
        if rows and rng.random() < .5:  # same unit again: correction, fork, gap, copy or another role
            row = json.loads(json.dumps(rng.choice(rows)))
            move = rng.randrange(6)
            if move == 0:
                row["subject"].update(issuer=issuer, role=role)
            elif move < 5:
                row["corrects"] = rng.choice([row["revision"], row["revision"], None, "r9"])
                row["revision"] = f"r{rng.randrange(1, 6)}"
        else:
            row = {"subject": {"issuer": issuer, "role": role, "capability": CAP, "release": "v1", "basis": rng.choice(["b1", "b1", "b2"])},
                   "observer": rng.choice(["o"] * 9 + ["o2"]), "scope": rng.choice(["s"] * 9 + ["s2"]), "authority": rng.choice(["a", "a", "a2"]),
                   "operation": f"op{rng.randrange(3)}", "unit": f"u{rng.randrange(3)}", "series": rng.choice(["KNC-GENESIS"] * 5 + ["EUR"]),
                   "revision": "r1", "corrects": None}
        row.update(observed=NOW - rng.choice([1, 100, 100, 100, 100, 0, -1]), mature=NOW + rng.choice([-50, 0, 1]), expires=NOW + rng.choice([-1, 0, 1, 100, 100, 100]),
                   outcome=rng.choice(["useful"] * 5 + ["adverse", "unknown", "censored"]), independent=rng.random() < .85, disputed=rng.random() < .1,
                   payment_disputed=rng.random() < .1, funding=funding, final=rng.random() < .85,
                   funder=None if funding == "free" else rng.choice(["f1", "f2", "f3", "demo:service", "demo:service-b", "demo:settlement", None]),
                   net="0" if funding == "free" else rng.choice(["0", "1", "30", "9007199254740991"]))
        if rng.random() < .06:
            row["funder"] = rng.choice(START)
        if rng.random() < .02:
            row["subject"]["issuer"] = rng.choice(START)
        if rng.random() < .03:
            row[rng.choice(["authority", "operation", "unit", "series", "observer", "scope"])] = rng.choice(["", " u", "a b", "u\u00e9", "u" * 257, None])
        if rng.random() < .03:
            row["subject"]["role"] = rng.choice(["oracle", "relay", ""])
        if rng.random() < .03:
            row["subject"][rng.choice(["issuer", "capability", "release", "basis"])] = rng.choice(["", "a b", "x\u00e9"])
        if rng.random() < .03:
            row["funding"] = rng.choice(["grant", "knc", ""])
        if rng.random() < .03:
            row["extra"] = "unexpected"
        if rng.random() < .04:
            name = rng.choice(["net", "observed", "outcome", "disputed", "revision", "funder"])
            row[name] = rng.choice(["-1", "01", "1.0", "9007199254740992", 1, None, True, "", "maybe", "failed"])
        rows.append(row)
    if rng.random() < .15:  # names that identify a row anywhere, sometimes two rows with one of them
        for row in rows:
            for name in ("revision", "corrects"):
                if row[name] is not None and rng.random() < .4:
                    row[name] = rng.choice(DIGESTS)
    if rng.random() < .18:
        raw_rows = json.dumps(rows, ensure_ascii=False, separators=(",", ":"))
        if rng.random() < .7:
            raw_rows = mutate_raw_text(rng, raw_rows)
        return {"observer": "o", "scope": "s", "now": NOW, "raw": raw_rows}
    return {"observer": "o", "scope": "s", "now": NOW, "rows": rows}


def comparison(rng, slugs):
    slug = "unknown-case" if rng.random() < .05 else rng.choice(list(slugs))
    facts = dict(slugs[slug]) if slug in slugs else {}
    if facts:
        for name in rng.sample(sorted(facts), rng.randrange(0, 3)):
            old = facts[name]
            facts[name] = rng.choice([None, not old if type(old) is bool else old, 0, 1, "x", "", " ", [], [""], [old], True, False, "0", 2**53, -1])
            if rng.random() < .2:
                del facts[name]
    if rng.random() < .05:
        facts["other"] = 1
    if rng.random() < .22:
        raw_facts = json.dumps(facts, ensure_ascii=False, separators=(",", ":"))
        if rng.random() < .7:
            raw_facts = mutate_raw_text(rng, raw_facts)
        return {"slug": slug, "raw": raw_facts}
    return {"slug": slug, "facts": facts}


def requests(rng, programs, slugs):
    op = rng.choice(["offer.check", "offer.check", "offer.signing_input", "offer.sign", "offer.verify", "directory.run", "directory.run",
                     "directory.run", "evidence.assess", "evidence.assess", "evidence.assess", "case.evaluate", "canonical"])
    if op == "directory.run":
        return op, directory(rng, programs)
    if op == "evidence.assess":
        return op, evidence(rng)
    if op == "case.evaluate":
        return op, comparison(rng, slugs)
    body = offer(rng, rng.choice(list(WHO)), rng.choice([1, 2]), rng.random() < .7)
    if op == "offer.verify":
        record = presigned(rng, body) if rng.random() < .4 else signed(rng, body, programs, rng.random() < .5)
        return (op, {"record": record, "trust": trust(rng)}) if record else ("offer.check", {"raw": json.dumps(body)})
    raw = text(rng, body, True)
    return op, {"raw": raw} | ({"secret_key": KEYS["service_a"]["seed"]} if op == "offer.sign" else {})


def exchange_directories(inp, programs, direct):
    """Export every state and compare each successor with the proper predecessor baseline."""
    found = []
    checks_done = 0
    export_inp = {name: inp[name] for name in ("now", "trust", "steps")}
    exported = {p.name: p.call("directory.export", export_inp) for p in programs}
    for p in programs:
        ok, answer = exported[p.name]
        error = None
        if not ok:
            error = "no answer"
        elif answer.get("status") == "unsupported":
            continue
        elif answer.get("status") != "ok":
            error = "export status"
        else:
            state_error = validate_handover_state(answer.get("value"))
            if state_error:
                error = "invalid export: " + state_error
        if error:
            return [{"op": "directory.run", "kind": error, "input": trim_long(export_inp),
                     "answers": {p.name: trim_long(answer) if ok else {"error": trim_long(answer)}}}], checks_done
    if any(ok and answer.get("status") == "unsupported" for ok, answer in exported.values()):
        return found, checks_done

    final_now = final_clock(inp["now"], inp["steps"])
    final_trust_value = final_trust(inp["trust"], inp["steps"])
    for predecessor in programs:
        state = exported[predecessor.name][1]["value"]
        for successor in programs:
            if successor.name == predecessor.name:
                continue
            for phase, steps in handover_checks(state, inp["steps"]):
                baseline = direct[predecessor.name]
                if has_trust_step(inp["steps"]):
                    baseline_inp = {
                        "now": inp["now"], "trust": inp["trust"],
                        "steps": restart_baseline_steps(inp["steps"], steps), "query": inp["query"],
                    }
                    baseline_ok, baseline = predecessor.call("directory.run", baseline_inp)
                    if not baseline_ok:
                        found.append({"op": "directory.run", "kind": "handover baseline no answer",
                                      "input": trim_long(baseline_inp), "answers": {predecessor.name: {"error": trim_long(baseline)}}})
                        break
                successor_inp = {"now": final_now, "trust": final_trust_value, "steps": steps, "query": inp["query"]}
                successor_ok, successor_answer = successor.call("directory.run", successor_inp)
                checks_done += 1
                if not successor_ok:
                    found.append({"op": "directory.run", "kind": "handover no answer", "input": trim_long(successor_inp),
                                  "answers": {successor.name: {"error": trim_long(successor_answer)}}})
                    break
                same, kind, _ = compare_two_responses("directory.run", baseline, successor_answer)
                if not same:
                    found.append({"op": "directory.run", "kind": "handover " + kind + " (" + phase + ")",
                                  "input": trim_long(successor_inp),
                                  "answers": {predecessor.name: trim_long(baseline), successor.name: trim_long(successor_answer)}})
                    break
    return found, checks_done


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--impl", action="append", required=True)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--count", type=int, default=2000)
    parser.add_argument("--show", type=int, default=5, help="disagreements to print for each kind")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    programs = [ImplProcess(*parse_impl_arg(raw)) for raw in args.impl]
    if len(programs) < 2:
        parser.error("two programs or more")
    raw = json.loads((HERE / "fixtures/cases.json").read_text(encoding="utf-8"))
    slugs = {c["input"]["slug"]: c["input"]["facts"] for c in (raw if isinstance(raw, list) else raw["cases"])
             if c["clause"].endswith("examples.MATCH")}
    rng = random.Random(args.seed)
    asked, answers, kinds, found = collections.Counter(), collections.Counter(), collections.Counter(), []
    handover_checks_done = 0
    for number in range(args.count):
        op, inp = requests(rng, programs, slugs)
        asked[op] += 1
        got = [p.call(op, inp) for p in programs]
        if not all(ok for ok, _ in got):
            problem = "no answer"
        else:
            first = got[0][1]
            answers[f"{op}: {first['status']}"] += 1
            problem = ""
            for _, other in got[1:]:
                same, kind, _ = compare_two_responses(op, first, other)
                if not same:
                    problem = kind
        if problem:
            kinds[f"{op}: {problem}"] += 1
            found.append({"number": number, "op": op, "kind": problem, "input": trim_long(inp),
                          "answers": {p.name: trim_long(a) if ok else {"error": trim_long(a)} for p, (ok, a) in zip(programs, got)}})
            if kinds[f"{op}: {problem}"] <= args.show:
                print(json.dumps(found[-1], ensure_ascii=True)[:4000])
        if (op == "directory.run" and all(ok for ok, _ in got)
                and all(answer.get("status") == "ok" for _, answer in got) and rng.random() < .25):
            direct = {p.name: answer for p, (_, answer) in zip(programs, got)}
            exchanged, done = exchange_directories(inp, programs, direct)
            handover_checks_done += done
            for difference in exchanged:
                difference["number"] = number
                kinds[f"directory.run: {difference['kind']}"] += 1
                found.append(difference)
                if kinds[f"directory.run: {difference['kind']}"] <= args.show:
                    print(json.dumps(difference, ensure_ascii=True)[:4000])
    for p in programs:
        p.close()
    report = {"schema": "WWAA-IMPL-DIFFERENTIAL/0.1", "programs": [p.name for p in programs], "seed": args.seed, "count": args.count,
              "generator": "sha256:" + hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "asked": dict(sorted(asked.items())), "answers_of_the_first_program": dict(sorted(answers.items())),
              "handover_checks": handover_checks_done,
              "disagreements": len(found), "kinds": dict(sorted(kinds.items())), "found": found}
    if args.out:
        args.out.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "found"}, indent=1))
    return bool(found)


if __name__ == "__main__":
    sys.exit(main())
