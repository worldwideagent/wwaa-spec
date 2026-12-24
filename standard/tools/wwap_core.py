"""The rules of WWAP Core as short, readable Python. Used to make and check the test vectors.

Standard library only. This is an aid for readers and for the vectors, not a product: it keeps no
durable state, opens no connection and must not hold a real key. The text in core.md decides.
"""

import base64
import datetime
import hashlib
import json
import os
import re

from slh_dsa import PARAMS, SLHDSA

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_INTEGER = 9007199254740991
FRAME = {"magic": b"WWAP", "version": 0x53}


class Refused(Exception):
    """A refusal with one of the registered error codes."""

    def __init__(self, code, detail=""):
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code


def _load(path):
    with open(os.path.join(HERE, path), encoding="utf-8") as file:
        return json.load(file)


SCHEMAS = {name.split(".")[0]: _load("schemas/" + name) for name in sorted(os.listdir(os.path.join(HERE, "schemas"))) if name.endswith(".schema.json")}
SCHEMA = {name: rule for schema in SCHEMAS.values() for name, rule in schema["$defs"].items()}
assert len(SCHEMA) == sum(len(schema["$defs"]) for schema in SCHEMAS.values()), "one name in two schemas"
RECORDS = {(r["name"], r["version"]): r for r in _load("registries/record-types.json")["entries"]}
SUITES = {r["name"]: r for r in _load("registries/suites.json")["entries"]}
OPERATIONS = {r["code"]: r for r in _load("registries/frame-operations.json")["entries"]}
NAMES = {n: {r["name"] for r in _load(f"registries/{n}.json")["entries"]} for n in ("rails", "refund-rules", "payee-roles")}
RAILS = {r["name"]: r for r in _load("registries/rails.json")["entries"]}
ERRORS = {r["code"] for r in _load("registries/errors.json")["entries"]}
EXTENSIONS = ("keep-delegations/1", "subject-to-availability/1", "charge/1")  # always critical
NEVER_CRITICAL = ("reversible-until/1", "records-lost/1", "charge-until/1")
DAY = datetime.timedelta(days=1)
SKEW = datetime.timedelta(seconds=300)
LONGEST_SILENCE = datetime.timedelta(seconds=300)
AFTER_A_PAUSE = datetime.timedelta(seconds=3600)
MOST_BYTES = 2097152  # of the documents of a quote and the goods of its order together


# 3.1 Encoding
def parse(raw):
    """Bytes to a record, or MALFORMED."""

    def pairs(items):
        out = {}
        for name, value in items:
            if name in out:
                raise Refused("MALFORMED", "duplicate member " + name)
            out[name] = value
        return out

    def integer(text):
        if text == "-0" or abs(int(text)) > MAX_INTEGER:
            raise Refused("MALFORMED", "integer " + text)
        return int(text)

    def never(text):
        raise Refused("MALFORMED", "number " + text)

    if raw.startswith(b"\xef\xbb\xbf"):
        raise Refused("MALFORMED", "byte order mark")
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_int=integer,
                           parse_float=never, parse_constant=never)
        _walk(value, 1)
    except (ValueError, RecursionError) as error:
        raise Refused("MALFORMED", str(error)[:80]) from None
    if not isinstance(value, dict):
        raise Refused("MALFORMED", "not an object")
    return value


def parse_file(raw):
    """A vector file: strict JSON, without the nesting and size limits of a record."""
    return json.loads(raw.decode("utf-8"))


def _walk(value, level):
    if isinstance(value, (dict, list)):
        if level > 64:
            raise Refused("MALFORMED", "nesting")
        for item in value.values() if isinstance(value, dict) else value:
            _walk(item, level + 1)
        for name in value if isinstance(value, dict) else ():
            name.encode("utf-8")
    elif isinstance(value, str):
        value.encode("utf-8")  # an unpaired surrogate fails here
    elif isinstance(value, float) or (type(value) is int and abs(value) > MAX_INTEGER):
        raise Refused("MALFORMED", "number")


def canonical(value):
    """RFC 8785 for the values that parse() accepts. Names sort by UTF-16 code units."""
    if isinstance(value, dict):
        names = sorted(value, key=lambda name: name.encode("utf-16-be"))
        return b"{" + b",".join(canonical(n) + b":" + canonical(value[n]) for n in names) + b"}"
    if isinstance(value, list):
        return b"[" + b",".join(canonical(item) for item in value) + b"]"
    return json.dumps(value, ensure_ascii=False).encode("utf-8")


# 4.1 and 4.2 Signed bytes and digests
def signed_bytes(record):
    label = f"{record['type']}/{record['version']}".encode("ascii")
    return label + b"\x00" + canonical({k: v for k, v in record.items() if k != "signatures"})


def _digest(p):
    return "shake256-512:" + hashlib.shake_256(b"shake256-512\x00" + p).hexdigest(64)


def digest(record):
    return _digest(signed_bytes(record))


def raw_digest(data):
    return _digest(b"wwap.raw/1\x00" + data)


def b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def unb64(text, size=None):
    if not re.fullmatch(r"[A-Za-z0-9_-]*", text) or len(text) % 4 == 1:
        raise Refused("MALFORMED", "base64url")
    data = base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
    if b64(data) != text or (size is not None and len(data) != size):
        raise Refused("MALFORMED", "base64url bits or length")
    return data


def key_id(suite, public_key):
    return "k" + raw_digest(suite.encode("ascii") + b"\x00" + public_key)[13:45]


# Schemas: the small part of JSON Schema 2020-12 that core.schema.json uses
def _fits(value, schema):
    if schema.get("$ref", "").endswith("#/$defs/digest") and isinstance(value, str):
        if value.startswith("shake256-512:"):
            return re.fullmatch(r"shake256-512:[0-9a-f]{128}", value) is not None
        if _fits(value, SCHEMA["digest"]):
            raise Refused("UNSUPPORTED_SUITE", "digest algorithm")
    if "$ref" in schema:
        return _fits(value, SCHEMA[schema["$ref"].split("/")[-1]])
    if "anyOf" in schema:
        return any(_fits(value, option) for option in schema["anyOf"])
    if "const" in schema:
        return type(value) is type(schema["const"]) and value == schema["const"]
    if "enum" in schema:
        return value in schema["enum"]
    kind = schema["type"]
    if kind == "null":
        return value is None
    if kind == "boolean":
        return isinstance(value, bool)
    if kind == "integer":
        return type(value) is int and schema["minimum"] <= value <= schema["maximum"]
    if kind == "string":
        return (isinstance(value, str) and schema.get("minLength", 0) <= len(value) <= schema.get("maxLength", 1 << 20)
                and re.search(schema.get("pattern", ""), value) is not None and not value.endswith("\n"))
    if kind == "array":
        return (isinstance(value, list) and schema["minItems"] <= len(value) <= schema["maxItems"]
                and all(_fits(item, schema["items"]) for item in value)
                and not (schema.get("uniqueItems") and len({canonical(v) for v in value}) != len(value)))
    if not isinstance(value, dict) or any(name not in value for name in schema.get("required", ())):
        return False
    fields, other = schema.get("properties", {}), schema.get("additionalProperties", True)
    for name, item in value.items():
        rule = fields.get(name, other)
        if rule is False or (isinstance(rule, dict) and not _fits(item, rule)):
            return False
    return True


def fits(value, name):
    """Whether a value has the structure of this entry of the schemas."""
    return _fits(value, SCHEMA[name])


def check_record(record, expected, known_extensions=EXTENSIONS):
    """Structure, type and extension rules. expected is the type that this step needs."""
    if not isinstance(record.get("type"), str) or type(record.get("version")) is not int or not 1 <= record["version"] <= 65535:
        raise Refused("MALFORMED", "type or version")
    if (record["type"], record["version"]) not in RECORDS or RECORDS[record["type"], record["version"]]["signer"] is None:
        raise Refused("UNSUPPORTED_RECORD", record["type"])
    if record["type"] != expected:
        raise Refused("BINDING_MISMATCH", "another record type")
    if not _fits(record, SCHEMA[expected]):
        raise Refused("MALFORMED", "schema")
    for item in record["signatures"]:
        unb64(item["value"], SUITES.get(item["suite"], {}).get("signature"))
    critical = record.get("critical_extensions", [])
    if critical != sorted(critical, key=lambda name: name.encode("utf-8")):
        raise Refused("MALFORMED", "order of critical extensions")
    given = record.get("extensions", {})
    for name in EXTENSIONS + NEVER_CRITICAL:
        if name in given and (not _fits(given[name], SCHEMA[name]) or (name in critical) != (name in EXTENSIONS)):
            raise Refused("MALFORMED", name)
    for name in critical:
        if name not in given or name not in known_extensions:
            raise Refused("UNSUPPORTED_CRITICAL", name)
    lists = {name: record[name] for name in ("usage", "required_profiles", "optional_profiles", "selected_profiles", "purposes",
                                             "profiles", "delegation_ids", "suites", "uses", "relations", "slice_ids", "pledges") if name in record}
    lists["rights"] = record["terms"]["rights"] if "terms" in record else []
    lists["documents"] = [item["content"]["digest"] for item in record["terms"]["documents"]] if "terms" in record else []
    lists["limits"] = [(x["asset_id"], x["record_keeper"] or "") for x in record["limits"]] if expected == "wwap.delegation" else []
    lists["kept delegations"] = given.get("keep-delegations/1", [])
    if expected == "wwap.open-operations-list":
        lists.update(revocations=record["revocations"], operations=[item["acceptance_digest"] for item in record["operations"]],
                     other=[item["digest"] for item in record["other"]], balances=[item["asset_id"] for item in record["balances"]])
    for name, items in lists.items():
        if items != sorted(set(items)):
            raise Refused("MALFORMED", "order of " + name)
        if name.endswith("profiles") and not all(re.fullmatch(r".+/[1-9][0-9]*", item) for item in items):
            raise Refused("MALFORMED", "profile name")
    times = {name: instant(value) for name, value in {**record, **given}.items()
             if name in ("issued_at", "not_before", "expires_at", "effective_at", "recorded_at", "since") + NEVER_CRITICAL and value is not None}
    if "expires_at" in times:
        period = times["expires_at"] - times.get("not_before", times.get("issued_at"))
        longest = {"wwap.delegation": 30 if "recover" in record.get("purposes", ()) else 400, "wwap.quote": 90, "wwap.manifest": 90}.get(expected, 366000)
        if not datetime.timedelta(0) < period <= longest * DAY:
            raise Refused("MALFORMED", "period")
    if expected == "wwap.quote" and int(record["price"]["amount"]) and record["terms"]["retain_seconds"] < 86400:
        raise Refused("MALFORMED", "retain_seconds")
    if expected == "wwap.quote":
        quoted_files(record)
    return record


def quoted_files(quote, order=None):
    """WIR-030: the documents of a quote and the goods of its order. One reply has to carry them all."""
    files = [item["content"] for item in quote.get("terms", {}).get("documents", ())] + ([order["goods"]] if order else [])
    if sum(int(item["size"]) for item in files) > MOST_BYTES:
        raise Refused("MALFORMED", "documents and goods are too large")
    return files


def instant(text):
    try:
        return datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        raise Refused("MALFORMED", "instant") from None


def seconds(text):
    """Seconds from 1970-01-01T00:00:00Z to an instant."""
    return int((instant(text) - datetime.datetime(1970, 1, 1)).total_seconds())


# 4.3 and 5 Signatures and identities
def _verified(record, keys):
    """Return the key ids with a good signature. One bad signature refuses the record."""
    p, good, skipped = signed_bytes(record), set(), 0
    for item in record["signatures"]:
        key = keys.get(item["key_id"])
        if item["suite"] not in PARAMS:
            skipped += 1
            continue
        value = unb64(item["value"], SUITES[item["suite"]]["signature"])
        if key is None or key["suite"] != item["suite"]:
            raise Refused("SIGNATURE_INVALID", "not a key of the signer")
        if not SLHDSA(item["suite"]).verify(p, value, unb64(key["public_key"])):
            raise Refused("SIGNATURE_INVALID", "bad signature")
        good.add(item["key_id"])
    return good, skipped


def _key_set(record):
    keys = record["keys"]
    names = [key["key_id"] for key in keys]
    if names != sorted(set(names)) or record["threshold"] > len(keys):
        raise Refused("MALFORMED", "key set")
    for key in keys:
        if key["key_id"] != key_id(key["suite"], unb64(key["public_key"], SUITES.get(key["suite"], {}).get("public_key"))):
            raise Refused("MALFORMED", "key id")
    return {key["key_id"]: key for key in keys}


def key_set_digest(keys, threshold):
    return digest({"type": "wwap.key-set", "version": 1, "keys": keys, "threshold": threshold})


def identity_state(records, confirmed=()):
    """Follow an identity from its first record to the newest one that was sent or that the receiver held before."""
    state, name, previous, issued = None, None, None, ""
    held = {record["sequence"]: record for record in confirmed}
    if records:
        check_record(records[0], "wwap.identity")
    first = int(records[0].get("sequence", "0")) if records else 0
    for position, record in enumerate([held[str(n)] for n in range(first) if str(n) in held] + list(records)):
        check_record(record, "wwap.identity")
        keys = _key_set(record)
        if record["next"] and record["threshold"] + record["next"]["threshold"] > 16:
            raise Refused("MALFORMED", "the next record could not carry both sets of signatures")
        if record["sequence"] != str(position) or record["identity"] != name or record["previous"] != previous:
            raise Refused("BINDING_MISMATCH", "identity chain")
        if record["issued_at"] < issued:
            raise Refused("BINDING_MISMATCH", "issued before the record it follows")
        issued = record["issued_at"]
        if state and (state["next"] is None or state["next"]
                      != {"keys_digest": key_set_digest(record["keys"], record["threshold"]), "threshold": record["threshold"]}):
            raise Refused("NOT_AUTHORIZED", "keys were not committed")
        before = (state["keys"], state["threshold"]) if state else ({}, 0)
        good, skipped = _verified(record, {**before[0], **keys})
        if len(good & set(keys)) < record["threshold"] or len(good & set(before[0])) < before[1]:
            raise Refused("UNSUPPORTED_SUITE" if skipped else "SIGNATURE_INVALID", "threshold")
        past = {**(state["past"] if state else {}), record["sequence"]: (keys, record["threshold"])}
        previous = digest(record)
        name = name or previous
        if record["sequence"] in held and digest(held[record["sequence"]]) != previous:
            raise Refused("IDENTITY_FORKED", record["sequence"])
        state = {"identity": name, "sequence": record["sequence"], "keys": keys, "threshold": record["threshold"],
                 "next": record["next"], "past": past, "kept": record.get("extensions", {}).get("keep-delegations/1", [])}
    if state is None or str(int(state["sequence"]) + 1) in held:
        return identity_state(list(confirmed))
    return state


SIGNER = {name: entry["signer"] for (name, _), entry in RECORDS.items()}


def signer_state(record, identity_records, confirmed=()):
    """WIR-024: the newest key state of the signer, from evidence that can hold several identities."""
    name = record[SIGNER.get(record["type"], "issuer")]
    mine = lambda records: [r for r in records if (r.get("identity") or digest(r)) == name]
    if not mine(identity_records) and not mine(confirmed):
        raise Refused("BINDING_MISMATCH", "no identity record of the signer")
    return identity_state(mine(identity_records), mine(confirmed))


def check_signer(record, state, at, delegations=(), revocations=()):
    """Check who signed a record. Return the delegation that was used, or None for the identity keys.

    delegations and revocations are those of this identity, sent or held before."""
    if record[SIGNER.get(record["type"], "issuer")] != state["identity"]:
        raise Refused("BINDING_MISMATCH", "another identity")
    purpose = RECORDS[(record["type"], record["version"])]["purpose"]
    working = {}
    for item in delegations if purpose else ():
        check_record(item, "wwap.delegation")
        _by_identity(item, state)
        working[item["key"]["key_id"]] = item
    good, skipped = _verified(record, {**{k: v["key"] for k, v in working.items()}, **state["keys"]})
    if len(good & set(state["keys"])) >= state["threshold"]:
        return None
    for name in sorted(good & set(working)):
        item = working[name]
        _key_set({"keys": [item["key"]], "threshold": 1})
        if item["identity_sequence"] != state["sequence"] and digest(item) not in state["kept"]:
            raise Refused("NOT_AUTHORIZED", "delegation from an earlier key set")
        if instant(item["not_before"]) - instant(at) > SKEW or instant(at) >= instant(item["expires_at"]):
            raise Refused("NOT_CURRENT", "delegation period")
        for stop in revocations:
            _by_identity(check_record(stop, "wwap.revocation"), state)
            if int(stop["identity_sequence"]) >= int(item["identity_sequence"]) and item["delegation_id"] in stop["delegation_ids"] and instant(stop["effective_at"]) <= instant(at):
                raise Refused("NOT_AUTHORIZED", "revoked")
        if purpose not in item["purposes"]:
            raise Refused("NOT_AUTHORIZED", "purpose")
        return item
    raise Refused("UNSUPPORTED_SUITE" if skipped else "SIGNATURE_INVALID", "threshold")


def _by_identity(record, state):
    """A delegation or revocation is signed with the keys of the identity record that it names."""
    if record["identity"] != state["identity"] or record["identity_sequence"] not in state["past"]:
        raise Refused("BINDING_MISMATCH", "another identity or sequence")
    keys, threshold = state["past"][record["identity_sequence"]]
    good, skipped = _verified(record, keys)
    if len(good) < threshold:
        raise Refused("UNSUPPORTED_SUITE" if skipped else "SIGNATURE_INVALID", record["type"])


# 7 One exchange
def _money(value):
    return value["asset_id"], value["exponent"], int(value["amount"])


def _current(record, at, code="NOT_CURRENT"):
    if instant(record["issued_at"]) - instant(at) > SKEW:
        raise Refused("NOT_CURRENT", "issued in the future")
    if "expires_at" in record and instant(at) >= instant(record["expires_at"]):
        raise Refused(code, "expired")


def check_manifest(manifest, at, held=None):
    """The rules of section 6, apart from the signatures. held is an older manifest that was verified before."""
    state = identity_state(manifest["identity_records"])
    if state["identity"] != manifest["issuer"]:
        raise Refused("BINDING_MISMATCH", "issuer")
    if int(manifest["limits"]["max_body_bytes"]) < 1048576:
        raise Refused("MALFORMED", "max_body_bytes")
    if int(manifest["revision"]) > seconds(manifest["issued_at"]):
        raise Refused("MALFORMED", "revision runs ahead of the clock")
    for name, field in (("services", "service_id"), ("assets", "asset_id")):
        if len({item[field] for item in manifest[name]}) != len(manifest[name]):
            raise Refused("MALFORMED", "repeated " + field)
    if held and (int(manifest["revision"]) < int(held["revision"])
                 or (manifest["revision"] == held["revision"] and digest(manifest) != digest(held))):
        raise Refused("NOT_CURRENT", "revision")
    _current(manifest, at)
    return state


def check_request(manifest, request, data, at, free=False):
    """What a provider checks before it makes a quote. data holds the input bytes. free says that this service has no price."""
    service = {item["service_id"]: item for item in manifest["services"]}.get(request["service_id"])
    if request["audience"] != manifest["issuer"] or service is None:
        raise Refused("BINDING_MISMATCH", "audience or service")
    if not set(request["usage"]) <= set(service["rights"]):
        raise Refused("USE_NOT_OFFERED", ", ".join(sorted(set(request["usage"]) - set(service["rights"]))))
    if request["input"]["media_type"] not in service["input_types"]:
        raise Refused("BINDING_MISMATCH", "media type")
    if str(len(data)) != request["input"]["size"] or raw_digest(data) != request["input"]["digest"]:
        raise Refused("BINDING_MISMATCH", "input bytes")
    if not set(request["required_profiles"]) <= set(manifest["profiles"]):
        raise Refused("UNSUPPORTED_PROFILE", ", ".join(sorted(set(request["required_profiles"]) - set(manifest["profiles"]))))
    priced = not free and any(pair["rail"] != "none" for pair in manifest["payment"])
    if priced and request["payment"] and not any(pair in manifest["payment"] for pair in request["payment"]):
        raise Refused("NOT_AVAILABLE", "no common way to pay")
    _current(request, at)


def charges(quote, answer=None):
    """WIR-041: what each payee of the quote receives. It is the whole price, unless the answer says less in charge/1."""
    most = [int(p["amount"]) for p in quote["terms"]["payees"]]
    asked = answer and answer.get("extensions", {}).get("charge/1")
    if asked is None:
        return most
    if len(asked) != len(most) or any(int(x) > y for x, y in zip(asked, most)):
        raise Refused("BINDING_MISMATCH", "charge/1 does not fit the payees of the quote")
    return [int(x) for x in asked]


def check_reply(quote, acceptance, record, data=None):
    """WIR-050 and WIR-036 for an operation, an answer or a receipt, after the signatures. data holds the answer bytes."""
    caller = record["audience" if record["type"] == "wwap.answer" else "caller"]
    if (caller, record["operation_key"], record["acceptance_digest"]) != (acceptance["caller"], acceptance["operation_key"], digest(acceptance)):
        raise Refused("BINDING_MISMATCH", "another operation")
    issuers = {"wwap.answer": (quote["issuer"],), "wwap.receipt": (quote["record_keeper"],)}
    if record["issuer"] not in issuers.get(record["type"], (quote["issuer"], quote["record_keeper"])):
        raise Refused("BINDING_MISMATCH", "another issuer")
    if data is not None and (str(len(data)), raw_digest(data)) != (record["content"]["size"], record["content"]["digest"]):
        raise Refused("BINDING_MISMATCH", "content bytes")
    if record["type"] == "wwap.answer":
        charges(quote, record)
    if record["type"] == "wwap.receipt":
        charged, returned, still = (_money(record[name]) for name in ("charged", "returned", "still_chargeable"))
        price = _money(quote["price"])
        if any(x[:2] != price[:2] for x in (charged, returned, still)):
            raise Refused("ASSET_MISMATCH")
        if (record["provider"], record["rail"]) != (quote["issuer"], quote["rail"]):
            raise Refused("BINDING_MISMATCH", "provider or rail")
        if returned[2] > charged[2] or charged[2] + still[2] > price[2]:
            raise Refused("BINDING_MISMATCH", "receipt amounts")
        if ([(p["identity"], p["role"]) for p in record["payees"]] != [(p["identity"], p["role"]) for p in quote["terms"]["payees"]]
                or sum(int(p["amount"]) for p in record["payees"]) != charged[2]):
            raise Refused("BINDING_MISMATCH", "payees do not add up")
        if (record["revision"] == "1") != (record["previous"] is None):
            raise Refused("BINDING_MISMATCH", "first revision")
    if record["type"] == "wwap.operation":
        state, paid = record["state"], int(quote["price"]["amount"]) > 0
        if (record["answer_digest"] is not None) != (state == "ready") or (record["code"] is not None and state in ("accepted", "ready")):
            raise Refused("BINDING_MISMATCH", "members that do not fit the state")
        apart = state == "failed" and quote["record_keeper"] != quote["issuer"]  # the provider never sent its answer
        if paid and state in ("ready", "failed") and record["receipt_digest"] is None and not apart:
            raise Refused("BINDING_MISMATCH", "a final state needs a receipt")


def check_quote(request, quote, at, assets):
    """What a caller checks before it accepts, after the signatures. assets comes from the manifest."""
    for name, wanted in (("issuer", request["audience"]), ("caller", request["caller"]),
                         ("service_id", request["service_id"]), ("request_digest", digest(request))):
        if quote[name] != wanted:
            raise Refused("BINDING_MISMATCH", name)
    offered, selected = set(request["required_profiles"]) | set(request["optional_profiles"]), set(quote["selected_profiles"])
    if not set(request["required_profiles"]) <= selected <= offered:
        raise Refused("UNSUPPORTED_PROFILE", "selection")
    if not set(request["usage"]) <= set(quote["terms"]["rights"]):
        raise Refused("BINDING_MISMATCH", "rights")
    if sum(int(p["amount"]) for p in quote["terms"]["payees"]) != int(quote["price"]["amount"]):
        raise Refused("BINDING_MISMATCH", "payees do not add up")
    if (quote["rail"] not in NAMES["rails"] or quote["terms"]["refund"] not in NAMES["refund-rules"]
            or any(p["role"] not in NAMES["payee-roles"] for p in quote["terms"]["payees"])):
        raise Refused("UNSUPPORTED_CRITICAL", "a name that this caller does not implement")
    if {k: quote["price"][k] for k in ("asset_id", "exponent")} not in assets:
        raise Refused("ASSET_MISMATCH")
    if quote["rail"] == "none" and int(quote["price"]["amount"]):
        raise Refused("BINDING_MISMATCH", "price without a rail")
    if RAILS[quote["rail"]]["record_keeper"] == "provider" and quote["record_keeper"] != quote["issuer"]:
        raise Refused("BINDING_MISMATCH", "record keeper does not fit the rail")
    if request["payment"] and quote["rail"] != "none" and {k: quote[k] for k in ("rail", "record_keeper")} not in request["payment"]:
        raise Refused("BINDING_MISMATCH", "not a way to pay that the request names")
    _current(quote, at, "QUOTE_EXPIRED")


def delegated_limit(delegation, quote):
    """WIR-022: the entry for this record keeper, or else the entry for all of them."""
    fits = [x for x in delegation["limits"] if (x["asset_id"], x["exponent"]) == _money(quote["price"])[:2]
            and x["record_keeper"] in (None, quote["record_keeper"])]
    return max(fits, key=lambda x: x["record_keeper"] or "", default=None)


def check_acceptance(quote, acceptance, at, delegation=None):
    """What a provider checks before its one durable decision, after the signatures."""
    for name, wanted in (("audience", quote["issuer"]), ("caller", quote["caller"]), ("quote_digest", digest(quote))):
        if acceptance[name] != wanted:
            raise Refused("BINDING_MISMATCH", name)
    price, limit = _money(quote["price"]), _money(acceptance["max_total"])
    if price[:2] != limit[:2]:
        raise Refused("ASSET_MISMATCH")
    if limit[2] < price[2]:
        raise Refused("LIMIT_TOO_LOW")
    if delegation is not None and limit[2]:
        entry = delegated_limit(delegation, quote)
        if entry is None or limit[2] > int(entry["max_per_operation"]):
            raise Refused("NOT_AUTHORIZED", "delegated limit")
    if instant(acceptance["expires_at"]) > instant(quote["expires_at"]):
        raise Refused("BINDING_MISMATCH", "the acceptance lasts longer than the quote")
    _current(acceptance, at)


class Books:
    """What a provider and a record keeper do alike. balance is the free money of the caller of the quotes, or None.

    other has the rows of WIR-055 for everything else that this caller has here."""

    def __init__(self, quotes, balance=None, other=()):
        self.quotes = {digest(quote): quote for quote in quotes}
        self.balance, self.other = balance, list(other)
        self.operations = {}
        self.nonces = set()
        self.delegations = {}  # by key: every delegation that came with an acceptance
        self.sequences, self.revocations = {}, {}  # by identity: what came as evidence of a question

    def _fresh(self, record, at):
        if abs(instant(record["issued_at"]) - instant(at)) > SKEW or (record["caller"], record["nonce"]) in self.nonces:
            raise Refused("NOT_CURRENT", "lookup")
        self.nonces.add((record["caller"], record["nonce"]))

    def _late(self, found, at):
        """What the passing of time alone changes. For a record keeper it is nothing."""

    def _open(self, found, at):
        """WIR-055: for a record keeper an operation is open while an amount is set aside."""
        return found["still"] > 0

    def _enter(self, scope, acceptance, at, delegation, **more):
        """Set the price aside, within the limits of a working key and the balance."""
        quote = self.quotes[acceptance["quote_digest"]]
        price, unit = int(quote["price"]["amount"]), {name: quote["price"][name] for name in ("asset_id", "exponent")}
        if delegation is not None and price:
            known = self.delegations.setdefault(delegation["key"]["key_id"], {})
            known[digest(delegation)] = delegation
            current = {name: item for name, item in known.items() if instant(at) < instant(item["expires_at"])}
            entries = [entry for entry in (delegated_limit(item, quote) for item in current.values()) if entry]
            total = sum(o["charged"] + o["still"] for o in self.operations.values() if o["delegation"] in current and o["unit"] == unit)
            if int(acceptance["max_total"]["amount"]) > min(int(e["max_per_operation"]) for e in entries) or total + price > min(int(e["max_total"]) for e in entries):
                raise Refused("NOT_AUTHORIZED", "delegated total")
        if self.balance is not None:
            if price > self.balance:
                raise Refused("FUNDS_NOT_AVAILABLE")
            self.balance -= price
        self.operations[scope] = {"acceptance_digest": digest(acceptance), "quote": acceptance["quote_digest"], "delegation": delegation and digest(delegation), "order": None,
                                  "state": "accepted", "unit": unit, "charged": 0, "still": price, "last": instant(at), **more}

    def _bar(self, scope, acceptance_digest, at):
        """WIR-040 and WIR-054: a refusal for an acceptance that was never recorded."""
        self.operations[scope] = {"acceptance_digest": acceptance_digest, "quote": None, "delegation": None, "order": None,
                                  "state": "refused", "unit": None, "charged": 0, "still": 0, "last": instant(at)}
        return self.operations[scope]

    def _book(self, found, charged, at):
        """Charge this much of what is set aside and free the rest."""
        if self.balance is not None:
            self.balance += found["still"] - charged
        found.update(charged=charged, still=0, last=instant(at))

    def open_operations(self, record, at, room=1024, evidence=()):
        """WIR-055: the lists for the identity that asks, with at most room rows in both together."""
        self._fresh(record, at)
        for item in evidence:
            if item["type"] == "wwap.revocation":
                self.revocations.setdefault(item["identity"], set()).add(digest(item))
            else:
                self.sequences[item["identity"] or digest(item)] = item["sequence"]
        asks, rows = record["caller"], []
        for (provider, caller, operation_key), found in self.operations.items():
            self._late(found, at)
            recent = record["since"] is not None and found["last"] >= instant(record["since"])
            if asks in {provider, caller} | named(found["order"]) and found["state"] != "refused" and (recent or self._open(found, at)):
                rows.append(("operations", found["acceptance_digest"], {
                    "acceptance_digest": found["acceptance_digest"], "operation_key": operation_key, "caller": caller, "provider": provider,
                    "record_keeper": self.quotes[found["quote"]]["record_keeper"],
                    "order_digest": found["order"] and digest(found["order"]), "state": found["state"],
                    "still_chargeable": {**found["unit"], "amount": str(found["still"])}, "delegation": found["delegation"]}))
        first = next(iter(self.quotes.values()))
        if asks == first["caller"]:
            rows += [("other", item["digest"], item) for item in self.other]
        rows = sorted((row for row in rows if row[1] > (record["after"] or "")), key=lambda row: row[1])
        return {"identity_sequence": self.sequences.get(asks, "0"), "revocations": sorted(self.revocations.get(asks, ())),
                **{name: [item for kind, _, item in rows[:room] if kind == name] for name in ("operations", "other")},
                "balances": [dict(first["price"], amount=str(self.balance))] if asks == first["caller"] and self.balance else [],
                "more": len(rows) > room}


def named(order):
    """Everyone whom an order of WWAP Trade names."""
    return {order["caller"], order["issuer"], order["arbiter"], *(part[name] for part in order["slices"] for name in ("payee", "event_by"))} if order else set()


class Provider(Books):
    """The decisions of WIR-022, 033, 034, 038, 040, 053 and 055 for a provider that is its own record keeper.

    A real provider makes each one in durable storage, and answers with signed records."""

    lost, announced, missing = None, None, None  # WIR-053: the restored backup, the manifest that says so, and the decisions that it lacks

    def _find(self, record, acceptance_digest):
        scope = (record["audience"], record["caller"], record["operation_key"])
        found = self.operations.get(scope)
        if found and found["acceptance_digest"] != acceptance_digest:
            raise Refused("OPERATION_KEY_CONFLICT")
        return scope, found

    def accept(self, acceptance, at, delegation=None):
        scope, found = self._find(acceptance, digest(acceptance))
        if found:
            return found["state"]
        if acceptance["quote_digest"] not in self.quotes:
            raise Refused("BINDING_MISMATCH", "unknown quote")
        quote = self.quotes[acceptance["quote_digest"]]
        if self.lost and instant(quote["issued_at"]) <= self.lost:
            raise Refused("QUOTE_EXPIRED", "issued before decisions were lost")
        if self._incomplete(at) and int(quote["price"]["amount"]):
            raise Refused("BUSY", "a record keeper without its records takes no new money")
        if any(o["quote"] == acceptance["quote_digest"] and o["state"] != "refused" for o in self.operations.values()):
            raise Refused("OPERATION_KEY_CONFLICT", "the quote was already accepted")
        check_acceptance(quote, acceptance, at, delegation)
        self._enter(scope, acceptance, at, delegation, due=instant(at) + datetime.timedelta(seconds=quote["terms"]["deliver_within_seconds"]),
                    keep=datetime.timedelta(seconds=quote["terms"]["retain_seconds"]))
        return "accepted"

    def _late(self, found, at):
        """WIR-034: an operation without a stored answer fails when the delivery time has passed."""
        if found and found["state"] == "accepted" and instant(at) >= found["due"]:
            self._end(found, "failed", at)

    def _open(self, found, at):
        return found["state"] in ("accepted", "unknown") or found["state"] == "ready" and instant(at) < found["last"] + found["keep"]

    def _end(self, found, state, at, answer=None):
        charged = sum(charges(self.quotes[found["quote"]], answer)) if state == "ready" else 0
        found.update(state=state, last=instant(at))
        if state in ("ready", "failed"):
            self._book(found, charged, at)

    def pause(self, begins, at):
        """WIR-057 moves the dates that others have to meet. The delivery time of a provider is its own."""

    def lookup(self, record, at):
        self._fresh(record, at)
        _, found = self._find(record, record["acceptance_digest"])
        if not found:
            raise Refused("BUSY" if self._incomplete(at) else "OPERATION_NOT_FOUND")
        self._late(found, at)
        return found["state"]

    def restore(self, keep, at):
        """WIR-053: a backup comes back that holds only the operations with these keys."""
        self.lost = instant(at)
        self.missing = {scope: found for scope, found in self.operations.items() if scope[2] not in keep}
        for scope in self.missing:
            del self.operations[scope]

    def rebuild(self, at):
        """The provider has found the missing decisions again in its payment records."""
        self.operations.update(self.missing)
        self.missing = None

    def announce(self, record, at):
        """WIR-053: the provider publishes a manifest with records-lost/1."""
        self.announced = instant(record["issued_at"])

    def _incomplete(self, at):
        """Whether decisions can still be missing. The provider cannot know which, so it stays careful until it has rebuilt them or 90 days are over."""
        return self.missing is not None and not (self.announced and instant(at) >= self.announced + 90 * DAY)

    def open_operations(self, record, at, room=1024, evidence=()):
        if self._incomplete(at):
            raise Refused("BUSY")
        return super().open_operations(record, at, room, evidence)

    def give_back(self, record, lookup, at):
        """A party shows the last operation record that this provider signed, with the quote and the acceptance. lookup shows who that is."""
        self._fresh(lookup, at)
        scope = (record["issuer"], record["caller"], record["operation_key"])
        if (lookup["operation_key"], lookup["acceptance_digest"]) != (record["operation_key"], record["acceptance_digest"]):
            raise Refused("BINDING_MISMATCH", "a lookup for another operation")
        if lookup["caller"] != record["caller"]:
            raise Refused("BUSY", "the party of this operation has not shown it yet")
        if scope in (self.missing or ()):
            self.operations[scope] = dict(self.missing.pop(scope), state=record["state"])
        return self._find({**record, "audience": record["issuer"]}, record["acceptance_digest"])[1]["state"]

    def sign_again(self, record, at):
        """WIR-029: after a change of keys the same quote gets a new signature, and its digest stays."""
        if digest(record) not in self.quotes:
            raise Refused("BINDING_MISMATCH", "unknown quote")
        _current(record, at, "QUOTE_EXPIRED")
        return digest(record)

    def close(self, record, at):
        _current(record, at)  # only an instant in the future is refused. A close has no upper age
        scope, found = self._find(record, record["acceptance_digest"])
        if not found and self._incomplete(at):
            raise Refused("BUSY")
        found = found or self._bar(scope, record["acceptance_digest"], at)
        self._late(found, at)
        return found["state"]

    def finish(self, operation_key, state, at, answer=None):
        for scope, found in self.operations.items():
            if scope[2] == operation_key:
                self._late(found, at)
                if state not in {"accepted": ("ready", "failed", "unknown"), "unknown": ("ready", "failed")}.get(found["state"], ()):
                    raise Refused("BINDING_MISMATCH", "state change")
                self._end(found, state, at, answer)
                return state
        raise Refused("OPERATION_NOT_FOUND")


class RecordKeeper(Books):
    """WIR-034, 038, 041, 054, 055 and 057: what a record keeper that is not the provider decides. acceptance is the signed record.

    The state is accepted while an amount is set aside or was charged, and refused after the key was barred."""

    def __init__(self, quotes, identity, balance=None, other=()):
        super().__init__(quotes, balance, other)
        self.identity = identity

    def _find(self, acceptance):
        scope = (acceptance["audience"], acceptance["caller"], acceptance["operation_key"])
        found = self.operations.get(scope)
        if found and found["acceptance_digest"] != digest(acceptance):
            raise Refused("OPERATION_KEY_CONFLICT")
        return scope, found

    def view(self, acceptance):
        """What the current receipt says. After a refusal of something that was never set aside there is no receipt."""
        found = self._find(acceptance)[1]
        money = lambda amount: found["unit"] and {**found["unit"], "amount": str(amount)}
        moved = {"charge_until": found["due"].strftime("%Y-%m-%dT%H:%M:%SZ")} if found["still"] and found.get("moved") else {}
        return {"state": found["state"], "charged": money(found["charged"]), "still_chargeable": money(found["still"]), "payees": [str(x) for x in found.get("payees", ())], **moved}

    def reserve(self, acceptance, at, delegation=None, order=None):
        """Set the price aside for the provider. The provider can begin when it holds this receipt."""
        scope, found = self._find(acceptance)
        if found and found["state"] == "refused":
            raise Refused("NOT_AUTHORIZED", "closed")
        if found:
            return
        quote = check_record(self.quotes[acceptance["quote_digest"]], "wwap.quote", EXTENSIONS + ("order/1",))
        if any(record["record_keeper"] != self.identity for record in (quote, order) if record):
            raise Refused("BINDING_MISMATCH", "the quote or the order names another record keeper")
        sells = quote.get("extensions", {}).get("order/1")
        if sells and (order is None or sells["order_digest"] != digest(order)):
            raise Refused("BINDING_MISMATCH", "the quote sells another order")
        quoted_files(quote, order)
        if any(o["quote"] == acceptance["quote_digest"] and o["state"] != "refused" for o in self.operations.values()):
            raise Refused("OPERATION_KEY_CONFLICT", "the quote was already accepted")
        check_acceptance(quote, acceptance, at, delegation)
        self._enter(scope, acceptance, at, delegation, order=order, payees=[0] * len(quote["terms"]["payees"]),
                    due=instant(acceptance["expires_at"]) + datetime.timedelta(seconds=quote["terms"]["deliver_within_seconds"]))

    def charge(self, acceptance, at, answer=None):
        """The provider sends its signed answer. The same answer again changes nothing. Without answer it asks for the whole price."""
        found = self._find(acceptance)[1]
        if found and found["state"] == "accepted" and not found["still"]:
            return
        if not found or found["state"] == "refused" or instant(at) >= found["due"]:
            raise Refused("NOT_AUTHORIZED", "closed, nothing set aside or too late")
        quote = self.quotes[found["quote"]]
        if answer is not None:
            check_reply(quote, acceptance, check_record(answer, "wwap.answer"))
        found["payees"] = charges(quote, answer)
        self._book(found, sum(found["payees"]), at)

    def close(self, acceptance, at, provider_agrees=False):
        """acceptance stands for the scope and the digest in the close. The close itself needs no other record."""
        scope, found = self._find(acceptance)
        if not found:
            self._bar(scope, digest(acceptance), at)
        elif found["still"] and (provider_agrees or instant(at) >= found["due"]):
            found["state"] = "refused"
            self._book(found, 0, at)

    def pause(self, begins, at):
        """WIR-057: begins and at are two notes in a row that a message from outside arrived."""
        length = instant(at) - instant(begins)
        for found in self.operations.values() if length > LONGEST_SILENCE else ():
            if "due" in found and instant(begins) < found["due"]:
                found.update(due=found["due"] + length + AFTER_A_PAUSE, moved=True)

    def lookup(self, record, at):
        """WIR-038: a party of the operation can ask. Nobody else learns that it exists."""
        self._fresh(record, at)
        for (provider, caller, _), found in self.operations.items():
            if found["acceptance_digest"] == record["acceptance_digest"] and record["caller"] in {provider, caller} | named(found["order"]):
                return
        raise Refused("OPERATION_NOT_FOUND")


def check_list(question, reply, revocations=(), sequence="0"):
    """WIR-055: whether a list answers this question, whether its issuer applies the caller's last change of keys, and how to ask on."""
    for name, wanted in (("issuer", question["audience"]), ("caller", question["caller"]), ("nonce", question["nonce"])):
        if reply[name] != wanted:
            raise Refused("BINDING_MISMATCH", name)
    digests = [item["acceptance_digest"] for item in reply["operations"]] + [item["digest"] for item in reply["other"]]
    if any(item <= (question["after"] or "") for item in digests):
        raise Refused("BINDING_MISMATCH", "not after the last digest")
    applied = int(reply["identity_sequence"]) >= int(sequence) and all(
        digest(item) in reply["revocations"] and instant(item["effective_at"]) <= instant(reply["recorded_at"]) for item in revocations)
    return {"change_applied": applied, "ask_after": max(digests, default=question["after"]) if reply["more"] else None}


def set_aside(quote, acceptance, records):
    """WIR-041: what the caller has spent, still holds back and can use again. A bad record changes nothing."""
    total, price = int(acceptance["max_total"]["amount"]), int(quote["price"]["amount"])
    receipts, refused, errors = {}, False, []
    for record in records:
        try:
            check_reply(quote, acceptance, record)
        except Refused as error:
            errors.append(error.code)
            continue
        if record["type"] == "wwap.receipt":
            receipts[digest(record)] = record
        elif record["state"] == "refused" and record["issuer"] == quote["record_keeper"] or price == 0 and record["state"] in ("ready", "failed", "refused"):
            refused = True
    good, followed, wrong = receipt_lines(receipts)
    errors += ["BINDING_MISMATCH"] * wrong
    spent, held = 0, 0 if refused and not receipts else total
    if good:
        # of the newest receipts of all lines, the one that frees less counts
        charged, returned, held = max((x for name, x in good.items() if name not in followed), key=_not_free)
        spent = charged - returned
    if refused and not any(charged for charged, _, _ in good.values()):
        held = 0
    result = {"spent": str(spent), "held": str(held), "free": str(total - spent - held)}
    return {**result, "errors": errors} if errors else result


def _not_free(amounts):
    charged, returned, still = amounts
    return charged - returned + still


def receipt_lines(receipts):
    """WIR-036: the amounts of the receipts that keep the rules, those that another one follows, and how many were refused."""
    good, followed, wrong = {}, set(), 0
    for revision in sorted({int(record["revision"]) for record in receipts.values()}):
        before = [name for name, record in receipts.items() if int(record["revision"]) == revision - 1]
        newest = [name for name in good if name not in followed]
        for name, record in receipts.items():
            if int(record["revision"]) != revision:
                continue
            charged, returned, still = now = [int(record[n]["amount"]) for n in ("charged", "returned", "still_chargeable")]
            linked = record["previous"] in before
            earlier = [record["previous"]] if linked and record["previous"] in good else newest
            fits = [e for e in earlier if charged >= good[e][0] and returned >= good[e][1] and charged + still <= good[e][0] + good[e][2]]
            if before and not linked or earlier and not fits:
                wrong += 1
                continue
            good[name] = now
            if fits:  # after a gap it can follow any line, so the one that frees less stays open
                followed.add(min(fits, key=lambda e: _not_free(good[e])))
    return good, followed, wrong


def convert(amount, exponent, target):
    """WIR-042: an amount written with another exponent, or a refusal. Nothing is ever rounded."""
    shift = target - exponent
    value, rest = (int(amount) * 10 ** shift, 0) if shift >= 0 else divmod(int(amount), 10 ** -shift)
    if rest or len(str(value)) > 38:
        raise Refused("ASSET_MISMATCH", "not exact in the target unit")
    return str(value)


# 9.1 Bodies
def _texts(value):
    """Every text inside a record."""
    if isinstance(value, str):
        yield value
    for item in value.values() if isinstance(value, dict) else value if isinstance(value, list) else ():
        yield from _texts(item)


def check_body(operation, body, reply=False):
    """The form of one body. Every record in it is checked on its own. A null code means a code that this reader does not know."""
    if reply and "code" in body:
        if not _fits(body, SCHEMA["body.error"]):
            raise Refused("MALFORMED", "error object")
        return {"body": "error", "code": body["code"] if body["code"] in ERRORS else None}
    if not _fits(body, SCHEMA["body." + operation + ("-reply" if reply else "")]):
        raise Refused("MALFORMED", "members of the body")
    for name in ("input", "content"):
        if body.get(name) is not None:
            unb64(body[name])
    names = set(_texts([value for name, value in body.items() if name not in ("input", "content", "objects")]))
    for item in body.get("objects", ()):
        if raw_digest(unb64(item)) not in names:
            raise Refused("BINDING_MISMATCH", "no record of the message names this object")
    if reply and operation == "quote":
        files = quoted_files(body["record"], next((item for item in body["with"] if item.get("type") == "wwap.order"), None))
        if not {item["digest"] for item in files} <= {raw_digest(unb64(item)) for item in body["objects"]}:
            raise Refused("BINDING_MISMATCH", "the bytes of a document or of the goods are missing")
    if "answer" in body:
        found, answer = body["operation"], body["answer"]
        if found is None and body["receipt"] is None:
            raise Refused("MALFORMED", "neither operation nor receipt")
        if body["content"] is not None and answer is None:
            raise Refused("BINDING_MISMATCH", "content without its answer")
        if answer is not None and (found is None or found.get("state") != "ready" or found.get("answer_digest") != digest(answer)):
            raise Refused("BINDING_MISMATCH", "answer without its operation")
    return {"body": "success"}


# 9.2 Frame
def frame(operation, body, response=False):
    data = canonical(body)
    return (FRAME["magic"] + bytes([FRAME["version"], operation]) + (1 if response else 0).to_bytes(2, "big")
            + len(data).to_bytes(4, "big") + data)


def unframe(data):
    if len(data) < 12 or data[:4] != FRAME["magic"] or data[4] != FRAME["version"]:
        raise Refused("MALFORMED", "header")
    operation, flags, size = data[5], int.from_bytes(data[6:8], "big"), int.from_bytes(data[8:12], "big")
    if operation not in OPERATIONS:
        raise Refused("UNSUPPORTED_RECORD", "operation")
    if size > OPERATIONS[operation]["max_body"]:
        raise Refused("TOO_LARGE")
    if flags not in (0, 1) or len(data) != 12 + size:
        raise Refused("MALFORMED", "flags or length")
    body = parse(data[12:])
    if canonical(body) != data[12:]:
        raise Refused("MALFORMED", "not canonical")
    return {"operation": operation, "response": bool(flags), "body": body}
