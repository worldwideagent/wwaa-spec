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
from run import ImplProcess, compare_two_responses, parse_impl_arg  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
KEYS = json.loads((HERE / "fixtures/KEYS.json").read_text(encoding="utf-8"))["keys"]
WHO = {"demo:service": "service_a", "demo:settlement": "settlement_a",
       "demo:service-b": "service_b", "demo:settlement-b": "other_a"}
CAP, PAY = "temporal-standing.examine", "settlement.clearing"
OPERATIONS = ["reserve", "status", "reconcile", "refund"]
NOW = 1_900_000_000
NINE = nine_keys()  # one signature more than a reader has to keep
START = ["SPEC_COMMONS_BOUNTY_POOL", "FOUNDER_CUSTODIAN_TREASURY", "worker_builtin_0", "worker_builtin_7", "worker_builtin_8",
         "HUMAN_CONTINUITY_ENDOWMENT", "UPSTREAM_SPEC_RIGHTS_POOL", "VERIFIER_AUDIT_POOL"]
DIGESTS = ["sha256:" + c * 64 for c in "abA"]
TEXTS = ["", " x", "x ", "x\t", "a b", "a" * 256, "a" * 257, "\u00e4", "\ud7ff", "a\u0000b", "\U0001f600", "null",
         "é", "a\u200bb", "a\u00a0", "\ufeffa", "x\n", 7, None, True, ["x"]]
NUMBERS = [0, 1, 2, 18, 19, 2**53 - 1, 2**53, -1, True, None, "1", 1.5]
URLS = ["https://a.example", "https://a.example/", "https://a.example:443/x", "https://a.example:0/x", "https://a.example:/x",
        "https://a.example:65536/x", "https://a.example:99999", "http://a.example", "HTTPS://a.example", "https://",
        "https:///x", "https://u@a.example", "https://a.example/x?y", "https://a.example/#z", "https://a.example/%41",
        "https://a%2eexample/x", "https://a.example/\\x", "https://[::1]/x", "https://[::1", "https://a.example/ä",
        "https://a.example/a b", "https://a.example/@x", "https://1.2.3.4/x", "https://a_b.example/x", "https://a..example/x",
        "https://.example/x", "https://A.Example/x", "https://a.example:08/x", "https://a.example:+8/x", "https://-a.example/x"]
RAW = [  # changes to the JSON text itself: (old, new)
    ('"sequence": 1', '"sequence": 1.0'), ('"sequence": 1', '"sequence": 1e0'), ('"sequence": 1', '"sequence": 01'),
    ('"sequence": 1', '"sequence": -1'), ('"sequence": 1', '"sequence": 1, "sequence": 1'), ('"exponent": 2', '"exponent": -0'),
    ('"sponsored": false', '"sponsored": False'), ('"issuer"', '"\\u0069ssuer"'), ('"demo"', '"\\u0064emo"'),
    ('"demo"', '"\\ud800"'), ('"demo"', '"de\\/mo"'), ("}", "}\n"), ("{", " \t\r\n{"), ("{", "\ufeff{"), ("{", "[{"),
    ('"demo"', "'demo'"), ('"terms"', '"terms" '), (', "', ',\n\n"'), ('"demo"', '"de\tmo"'), ('"sequence": 1', '"sequence": 1E400')]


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
        old = target[name]
        pool = URLS if name == "endpoint" else NUMBERS if type(old) is int else [True, False, None, 0, "false"] if type(old) is bool else \
            [[], None, ["status"], ["status", "status"], ["status", "reconcile", ""], old + old, {}, ["demo:settlement"]] if type(old) is list else TEXTS
        target[name] = rng.choice(pool)
    elif kind == 4:
        target["profile"] = rng.choice(["WWAP-SERVICE/0.2", "WWAP-SERVICE/1", "WWAP-SERVICE/", "WWAP-SERVICE/0.1 ", "OTHER/0.1", "WWAP-SERVICE/0.10", None])
    elif kind == 5 and body.get("rails"):
        body["rails"] = body["rails"] * rng.choice([2, 17])
    else:
        body["sequence"] = rng.choice(NUMBERS)
    return body


def text(rng, body, wild):
    raw = json.dumps(body, ensure_ascii=rng.random() < .5)
    if wild and rng.random() < .4:
        old, new = rng.choice(RAW)
        raw = raw.replace(old, new, 1)
    return raw


def trust(rng):
    out = []
    for issuer, key in WHO.items():
        if rng.random() < .97:
            roles = ["settlement"] if "settlement" in issuer else ["service", "adapter"]
            out.append({"issuer": issuer, "public_key": KEYS[key]["public_key"], "roles": roles, "audiences": ["demo"]})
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
    return record


def presigned(rng, body):
    """A signature over a record that no program would sign: too large, damaged or of another version."""
    if rng.random() < .3:
        body = body | {"extra": "x" * 131072}
    if rng.random() < .3:
        body = body | {"profile": rng.choice(["WWAP-SERVICE/0.2", "WWAP-SERVICE/12.0", "WWAP-OTHER/0.1"])}
    seed = KEYS[WHO.get(str(body.get("issuer")), "service_a")]["seed"]
    try:
        signature = ed25519_sign(seed, signing_input_bytes(body))[1]
    except (KeyError, TypeError, ValueError, AttributeError):
        return None
    if rng.random() > .7:
        signature = rng.choice(["00" * 64, "00", " ", "xyz", "", "SYNTHETIC-PLACEHOLDER", "\u00e9", signature.upper(), signature + " ", None, 1])
    return jcs_serialize(body | {"signature": signature})


def witnessed(rng, programs):
    """One body with up to nine signatures, sometimes a newer one, and restarts."""
    body = offer(rng, "demo:service-b", rng.choice([1, 2]))
    steps = []
    for seed, _ in rng.sample(NINE, rng.choice([2, 8, 9, 9])):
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


def directory(rng, programs):
    steps = []
    for _ in range(rng.randrange(1, 9)):
        roll = rng.random()
        if roll < .08:
            steps.append({"restart": True})
        elif roll < .16:
            steps.append({"now": NOW + rng.choice([0, 1, 499, 500, 501])})
        else:
            record = signed(rng, offer(rng, rng.choice(list(WHO)), rng.choice([1, 1, 2, 2, 3]), rng.random() < .12), programs, rng.random() < .1)
            if rng.random() < .05:
                record = presigned(rng, offer(rng, rng.choice(list(WHO)), rng.choice([2, 3]), rng.random() < .3))
            if record:
                steps.append({"ingest": record, "source": rng.choice("ab")})
                if rng.random() < .1:
                    steps.append(dict(steps[-1], source="b"))
    trusted = trust(rng)
    if rng.random() < .06:
        place = rng.randrange(len(steps) + 1)
        steps[place:place] = witnessed(rng, programs)
        trusted += [{"issuer": "demo:service-b", "public_key": public, "roles": ["service", "adapter"], "audiences": ["demo"]}
                    for _, public in NINE]
    role = rng.choice(["service", "service", "service", "adapter", "settlement"])
    query = {"role": role, "capability": PAY if role == "settlement" else CAP, "audience": rng.choice(["demo"] * 9 + ["other"])}
    for name, values in {"effect": ["observe", "execute", "settle"], "terms": ["t1", "t2"], "proof": ["p1", "p2"], "release": ["v1", "v2"],
                         "asset_id": ["KNC-GENESIS", "EUR"], "rail_id": ["clearing", "sepa"], "operations": [["refund"], ["reserve"], ["status"], ["reserve", "refund"], []],
                         "issuers": [["demo:service"], ["demo:service-b", "demo:settlement"], []], "settlers": [["demo:settlement"], ["demo:settlement-b"], []],
                         "include_sponsored": [True, True, False], "paid": ["free", "paid"]}.items():
        if rng.random() < .15:
            query[name] = rng.choice(values)
    return {"now": NOW, "trust": trusted, "steps": steps, "query": query}


CHANGES = [{"net": "0"}, {"net": "1"}, {"net": "31"}, {"outcome": "adverse"}, {"outcome": "unknown"}, {"independent": False}, {"independent": True},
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
                   outcome=rng.choice(["useful"] * 5 + ["adverse", "unknown"]), independent=rng.random() < .85, disputed=rng.random() < .1,
                   payment_disputed=rng.random() < .1, funding=funding, final=rng.random() < .85,
                   funder=None if funding == "free" else rng.choice(["f1", "f2", "f3", "demo:service", "demo:service-b", "demo:settlement", None]),
                   net="0" if funding == "free" else rng.choice(["0", "1", "30", "9007199254740991"]))
        if rng.random() < .06:
            row["funder"] = rng.choice(START)
        if rng.random() < .02:
            row["subject"]["issuer"] = rng.choice(START)
        if rng.random() < .02:
            row[rng.choice(["authority", "operation", "unit", "series"])] = rng.choice(["", " u", "u" * 257, None])
        if rng.random() < .04:
            name = rng.choice(["net", "observed", "outcome", "disputed", "revision", "funder"])
            row[name] = rng.choice(["-1", "01", "1.0", "9007199254740992", 1, None, True, "", "maybe"])
        rows.append(row)
    if rng.random() < .15:  # names that identify a row anywhere, sometimes two rows with one of them
        for row in rows:
            for name in ("revision", "corrects"):
                if row[name] is not None and rng.random() < .4:
                    row[name] = rng.choice(DIGESTS)
    return {"observer": "o", "scope": "s", "now": NOW, "rows": rows}


def comparison(rng, slugs):
    slug = rng.choice(list(slugs))
    facts = dict(slugs[slug])
    for name in rng.sample(sorted(facts), rng.randrange(0, 3)):
        old = facts[name]
        facts[name] = rng.choice([None, not old if type(old) is bool else old, 0, 1, "x", "", " ", [], [""], [old], True, False, "0", 2**53, -1])
        if rng.random() < .2:
            del facts[name]
    if rng.random() < .05:
        facts["other"] = 1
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
                if same and first["status"] != "ok" and first.get("class") != other.get("class"):
                    same, kind = False, f"class {first.get('class')} and {other.get('class')}"
                if not same:
                    problem = kind
        if problem:
            kinds[f"{op}: {problem}"] += 1
            found.append({"number": number, "op": op, "kind": problem, "input": inp,
                          "answers": {p.name: a if ok else {"error": a} for p, (ok, a) in zip(programs, got)}})
            if kinds[f"{op}: {problem}"] <= args.show:
                print(json.dumps(found[-1], ensure_ascii=True)[:4000])
    for p in programs:
        p.close()
    report = {"schema": "WWAA-IMPL-DIFFERENTIAL/0.1", "programs": [p.name for p in programs], "seed": args.seed, "count": args.count,
              "generator": "sha256:" + hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "asked": dict(sorted(asked.items())), "answers_of_the_first_program": dict(sorted(answers.items())),
              "disagreements": len(found), "kinds": dict(sorted(kinds.items())), "found": found}
    if args.out:
        args.out.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "found"}, indent=1))
    return bool(found)


if __name__ == "__main__":
    sys.exit(main())
