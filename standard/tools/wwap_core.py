"""The rules of WWAP Core as short, readable Python. Used to make and check the test vectors.

Standard library only. This is an aid for readers and for the vectors, not a product: it keeps no
durable state, opens no connection and must not hold a real key. The text in core.md decides.
"""

import base64
import copy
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
NEVER_CRITICAL = ("reversible-until/1", "records-lost/1", "charge-until/1", "rehash/1")
PLACES = {"keep-delegations/1": "wwap.identity", "rehash/1": "wwap.identity", "subject-to-availability/1": "wwap.quote", "order/1": "wwap.quote", "charge/1": "wwap.answer",
          "reversible-until/1": "wwap.receipt", "charge-until/1": "wwap.receipt", "records-lost/1": "wwap.manifest"}
ALGORITHMS = ["shake256-512"]  # the digest algorithms that this reader implements. A vector can add test-shake256-512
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


def _digest(p, algorithm="shake256-512"):
    return algorithm + ":" + hashlib.shake_256(algorithm.encode("ascii") + b"\x00" + p).hexdigest(64)


def digest(record, algorithm="shake256-512"):
    return _digest(signed_bytes(record), algorithm)


def names(text, record):
    """WIR-013: whether this text is a digest of the record. It is computed with the algorithm that the text names."""
    algorithm = text.split(":")[0]
    if algorithm not in ALGORITHMS:
        raise Refused("UNSUPPORTED_SUITE", "digest algorithm")
    return text == digest(record, algorithm)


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
        if value.split(":")[0] in ALGORITHMS:
            return re.fullmatch(r"[a-z0-9-]+:[0-9a-f]{128}", value) is not None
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


def check_record(record, expected, known_extensions=EXTENSIONS, definitions=None):
    """Structure, type and extension rules. expected is the type that this step needs. definitions holds the texts under a URI that this reader implements,
    each with the rules that it replaces and its digest."""
    definitions = definitions or {}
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
    given = {name: value for name, value in record.get("extensions", {}).items() if PLACES.get(name, expected) == expected}
    if "rehash/1" in given and isinstance(given["rehash/1"], dict) and given["rehash/1"].get("algorithm") not in ALGORITHMS:
        del given["rehash/1"]  # WIR-052: for this reader it has no effect
    for name in EXTENSIONS + NEVER_CRITICAL:
        if name in given and (not _fits(given[name], SCHEMA[name]) or (name in critical) != (name in EXTENSIONS)):
            raise Refused("MALFORMED", name)
    for name in critical:
        if name not in given or name not in known_extensions and name not in definitions:
            raise Refused("UNSUPPORTED_CRITICAL", name)
        if definitions.get(name, {}).get("replaces"):  # WIR-005: the signed value names the rules that this text replaces
            stated = given[name] if isinstance(given[name], dict) else {}
            if (stated.get("replaces"), stated.get("definition")) != (definitions[name]["replaces"], definitions[name]["definition"]):
                raise Refused("MALFORMED", "replaced rules or definition")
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
    times = {name: instant(record[name]) for name in ("issued_at", "not_before", "expires_at", "effective_at", "recorded_at", "since", "reversible_until") if record.get(name) is not None}
    for name in ("reversible-until/1", "records-lost/1", "charge-until/1"):
        instant(given.get(name, "2026-01-01T00:00:00Z"))
    if "expires_at" in times:
        period = times["expires_at"] - times.get("not_before", times.get("issued_at"))
        longest = {"wwap.delegation": 30 if "recover" in record.get("purposes", ()) else 400, "wwap.quote": 90, "wwap.manifest": 90}.get(expected, 366000)
        if not datetime.timedelta(0) < period <= longest * DAY:
            raise Refused("MALFORMED", "period")
    if expected == "wwap.quote" and int(record["price"]["amount"]) and record["terms"]["retain_seconds"] < 86400:
        raise Refused("MALFORMED", "retain_seconds")
    if expected == "wwap.quote":
        quoted_files(record)
    if expected == "wwap.paid-out" and (record["for"] is None) != (record["account"] == "missing"):
        raise Refused("BINDING_MISMATCH", "a payment that left for no record is missing")
    if expected in ("wwap.paid-in", "wwap.paid-out") and record["book"] is None and (record["account"] == "missing" or record["account"].startswith("book:")):
        raise Refused("BINDING_MISMATCH", "only a book has this account")
    if expected == "wwap.answer" and int(record["content"]["size"]) > MOST_BYTES:
        raise Refused("MALFORMED", "the content is too large")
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
    """Return the key ids with a good signature, and those that were skipped. One bad signature refuses the record."""
    p, good, skipped = signed_bytes(record), set(), set()
    for item in record["signatures"]:
        key = keys.get(item["key_id"])
        if item["suite"] not in PARAMS:
            skipped.add(item["key_id"])
            continue
        value = unb64(item["value"], SUITES[item["suite"]]["signature"])
        if key is None or key["suite"] != item["suite"]:
            raise Refused("SIGNATURE_INVALID", "not a key of the signer")
        if not SLHDSA(item["suite"]).verify(p, value, unb64(key["public_key"])):
            raise Refused("SIGNATURE_INVALID", "bad signature")
        good.add(item["key_id"])
    return good, skipped


def _enough(good, skipped, threshold):
    """WIR-016: skipped signatures change the code only when they could have reached the threshold."""
    if len(good) < threshold:
        raise Refused("UNSUPPORTED_SUITE" if len(good | skipped) >= threshold else "SIGNATURE_INVALID", "threshold")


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


class Ended(Refused):
    """WIR-019: this reader cannot check a later identity record to the end, and the record ends the earlier key state."""


def _follow(state, record):
    """WIR-019: the key state after one more record of an identity. state is None before the first record."""
    lacking = None
    try:
        check_record(record, "wwap.identity")
    except Refused as error:
        if state is None or record.get("type") != "wwap.identity" or not error.code.startswith("UNSUPPORTED") or not _fits(record.get("signatures"), SCHEMA["signatures"]):
            raise
        lacking = error
    last = state["records"][-1] if state else {"issued_at": ""}
    wanted = (str(int(state["sequence"]) + 1), state["identity"]) if state else ("0", None)
    if (record.get("sequence"), record.get("identity")) != wanted or (record.get("previous") is None) != (state is None):
        raise Refused("BINDING_MISMATCH", "identity chain")
    if state and str(record["previous"]).split(":")[0] in ALGORITHMS and not names(record["previous"], last):
        raise Refused("BINDING_MISMATCH", "identity chain")
    if state and state["next"] is None:
        raise Refused("NOT_AUTHORIZED", "the key changes have ended")
    old, needed = (state["keys"], state["threshold"]) if state else ({}, 0)
    if record["version"] != 1:  # only the members that every version keeps
        _enough(*_verified({**record, "signatures": [s for s in record["signatures"] if s["key_id"] in old]}, old), needed)
        raise Ended(lacking.code)
    keys = _key_set(record)
    if record["issued_at"] < last["issued_at"]:
        raise Refused("BINDING_MISMATCH", "issued before the record it follows")
    if state and (record["threshold"] != state["next"]["threshold"]
                  or not names(state["next"]["keys_digest"], {"type": "wwap.key-set", "version": 1, "keys": record["keys"], "threshold": record["threshold"]})):
        raise Refused("NOT_AUTHORIZED", "keys were not committed")
    if not lacking and record["next"] and record["threshold"] + record["next"]["threshold"] > 16:
        raise Refused("MALFORMED", "the next record could not carry both sets of signatures")
    good, skipped = _verified(record, {**old, **keys})
    try:
        _enough(good & set(keys), skipped - set(old) | skipped & set(keys), record["threshold"])
        _enough(good & set(old), skipped - set(keys) | skipped & set(old), needed)
    except Refused as error:
        raise Ended(error.code) if state and error.code == "UNSUPPORTED_SUITE" else error
    if lacking:
        raise Ended(lacking.code)
    given, earlier = record.get("extensions", {}), state["records"] if state else []
    again = given.get("rehash/1", {})
    if again.get("algorithm") in ALGORITHMS and [digest(r, again["algorithm"]) for r in earlier] != again["digests"]:
        raise Refused("BINDING_MISMATCH", "rehash/1")
    return {"identity": state["identity"] if state else digest(record), "sequence": record["sequence"], "keys": keys, "threshold": record["threshold"], "next": record["next"],
            "past": {**(state["past"] if state else {}), record["sequence"]: (keys, record["threshold"])}, "kept": given.get("keep-delegations/1", []), "records": earlier + [record]}


def identity_state(records, confirmed=(), retired=(), recorded=()):
    """Follow an identity from its first record to the newest one that was sent or that the receiver held before.

    retired holds the digest algorithms that count no longer, and recorded the records whose digests were noted before that."""
    states, held = [], {record["sequence"]: record for record in confirmed}
    first = int(records[0]["sequence"]) if records and re.fullmatch(r"[0-9]{1,9}", str(records[0].get("sequence"))) else 0
    for record in [held[str(n)] for n in range(first) if str(n) in held] + list(records):
        beside = bool(states) and record.get("sequence") == states[-1]["sequence"] != "0"  # two records with one sequence
        before = states[:-1] if beside else states
        state = _follow(before[-1] if before else None, record)
        other = states[-1]["records"][-1] if beside else held.get(record["sequence"], record)
        if digest(other) != digest(record):
            raise Refused("IDENTITY_FORKED", record["sequence"])
        states = before + [state]
    if not states or str(len(states)) in held:
        return identity_state(list(confirmed), (), retired, recorded)
    _not_retired(states[-1]["records"], retired, [digest(r) for r in [*confirmed, *recorded]])
    return states[-1]


def _not_retired(chain, retired, recorded):
    """WIR-051 and WIR-052: every record was noted in time, is held by a later one that was, or needs no retired algorithm."""
    only = lambda record: all(item["suite"] in retired for item in record["signatures"])
    for place, record in enumerate(chain):
        texts = [record["previous"], chain[place - 1]["next"]["keys_digest"]] if place else [digest(record)]
        later = [r for r in chain[place + 1:] if digest(r) in recorded]
        again = [r["extensions"]["rehash/1"]["algorithm"] for r in later if "rehash/1" in r.get("extensions", {})]
        weak = only(record) and all(only(r) for r in later) or {text.split(":")[0] for text in texts} & set(retired) and not set(again) - set(retired)
        if weak and digest(record) not in recorded:
            raise Refused("UNSUPPORTED_SUITE", "a retired algorithm")


def learn(held, record):
    """WIR-019: a later identity record arrives as evidence. Return the records that count from now on, and the code that ends the identity here, or None."""
    try:
        state = identity_state([record], held)
        return state["records"], None
    except Ended as error:
        return held, error.code
    except Refused:
        return held, None


def check_evidence(identity_records):
    """WIR-024: the records of one identity stand together, in order of sequence."""
    before, place, seen = [], -1, set()
    for record in identity_records:
        name = record.get("identity") or digest(record)
        if name in before[:-1] or before and name == before[-1] and int(record["sequence"]) < place:
            raise Refused("MALFORMED", "order of the identity records")
        if digest(record) in seen:
            raise Refused("MALFORMED", "the same identity record twice")
        before, place = before + [name] * (name not in before), int(record["sequence"])
        seen.add(digest(record))


SIGNER = {name: entry["signer"] for (name, _), entry in RECORDS.items()}


def signer_state(record, identity_records, confirmed=(), noted=None):
    """WIR-024: the newest key state of the signer, from evidence that can hold several identities.

    noted is what the verifier, or a source that it accepts, recorded earlier (WIR-021): the digest of a statement and the sequence that was current then."""
    name = record[SIGNER.get(record["type"], "issuer")]
    check_evidence(identity_records)
    mine = lambda records: [r for r in records if (r.get("identity") or digest(r)) == name]
    if not mine(identity_records) and not mine(confirmed):
        raise Refused("BINDING_MISMATCH", "no identity record of the signer")
    then = lambda records: [r for r in records if noted is None or not names(noted["digest"], record) or int(r["sequence"]) <= int(noted["identity_sequence"])]
    return identity_state(then(mine(identity_records)), then(mine(confirmed)))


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
    mine = set(state["keys"])
    if skipped - mine:  # one of them can be a working key
        raise Refused("UNSUPPORTED_SUITE", "working key")
    _enough(good & mine, skipped & mine, state["threshold"])


def _by_identity(record, state):
    """A delegation or revocation is signed with the keys of the identity record that it names."""
    if record["identity"] != state["identity"] or record["identity_sequence"] not in state["past"]:
        raise Refused("BINDING_MISMATCH", "another identity or sequence")
    keys, threshold = state["past"][record["identity_sequence"]]
    _enough(*_verified(record, keys), threshold)


class Memory:
    """WIR-021 and WIR-023: what a verifier keeps about one identity. Every record was verified before.

    room is the number of revocations that it can keep. Each result of use is current, or as-of with the age of the information."""

    IDLE = 400 * DAY

    def __init__(self, room):
        self.room, self.sequence, self.known_at, self.lost_at, self.last = room, None, None, None, None
        self.missing = -1  # the highest identity_sequence of a revocation that found no room
        self.delegations, self.revocations = {}, {}
        self.shown, self.keeps = {}, ()  # every delegation that ever came with a statement, for the code of a refusal

    def receive(self, at, sequence=None, keeps=(), delegations=(), revocations=(), asked_at=None, issued_at=None):
        """asked_at is the instant of the question that these records answer. issued_at, the instant inside a record, decides nothing."""
        self.last, self.known_at = at, self.known_at or at
        if asked_at:
            self.known_at = max(self.known_at, asked_at, key=instant)
            if self.lost_at and instant(asked_at) > instant(self.lost_at):
                self.lost_at = None
        if sequence is not None and int(sequence) > int(self.sequence or "-1"):
            self.sequence, self.keeps = sequence, tuple(keeps)
            self.delegations = {name: item for name, item in self.delegations.items() if name in keeps or item["identity_sequence"] == sequence}
            self.revocations = {name: item for name, item in self.revocations.items() if set(item["delegation_ids"]) & set(keeps) or item["identity_sequence"] == sequence}
        self.delegations.update({item["delegation_id"]: item for item in delegations})
        self.shown.update({item["delegation_id"]: item for item in delegations})
        for item in revocations:
            self._forget(at)
            if self._adds_nothing(item):
                continue
            if len(self.revocations) < self.room or item["digest"] in self.revocations:
                self.revocations[item["digest"]] = item
            else:
                self.missing = max(self.missing, int(item["identity_sequence"]))  # it can name each delegation up to this sequence

    def _adds_nothing(self, item):
        return all(any(name in stop["delegation_ids"] and int(stop["identity_sequence"]) >= int(item["identity_sequence"]) for stop in self.revocations.values())
                   for name in item["delegation_ids"])

    def _forget(self, at):
        over = {name for name, item in self.delegations.items() if instant(at) >= instant(item["expires_at"])}
        self.revocations = {name: item for name, item in self.revocations.items() if not set(item["delegation_ids"]) <= over}

    def lose(self, at):
        """The store comes back and can lack its newest records."""
        self.lost_at = at

    def tidy(self, at):
        """Forget what may be forgotten."""
        held = bool(self.delegations or self.revocations)
        self._forget(at)
        named = {name for item in self.revocations.values() for name in item["delegation_ids"]}
        self.delegations = {name: item for name, item in self.delegations.items() if name in named or instant(at) < instant(item["expires_at"])}
        if held:
            self.last = at  # until now it held a record of this identity
        elif self.last and instant(at) - instant(self.last) >= self.IDLE:
            self.sequence = self.known_at = self.last = None
            self.shown, self.missing = {}, -1

    def use(self, delegation_id, at, recent_seconds, spend=False):
        """Whether this delegation counts as current for a statement. recent_seconds is what the policy of the verifier asks for this action."""
        self.last, item = at, self.shown.get(delegation_id)
        if item is None:
            raise Refused("SIGNATURE_INVALID", "a delegation that the verifier does not hold")
        if item["identity_sequence"] != self.sequence and delegation_id not in self.keeps:
            raise Refused("NOT_AUTHORIZED", "ended by a newer identity record")
        if instant(at) >= instant(item["expires_at"]):
            raise Refused("NOT_CURRENT", "delegation period")
        if any(delegation_id in stop["delegation_ids"] for stop in self.revocations.values()):
            raise Refused("NOT_AUTHORIZED", "revoked")
        missing = int(item["identity_sequence"]) <= self.missing
        if spend and (missing or self.lost_at):
            raise Refused("NOT_AUTHORIZED" if missing else "BUSY", "a revocation can be missing")
        old = instant(at) - instant(self.known_at) > datetime.timedelta(seconds=recent_seconds)
        return {"report": "as-of", "time": self.known_at} if self.lost_at or missing or old else {"report": "current"}

    def view(self):
        return {"sequence": self.sequence, "revocations": sorted(self.revocations), "time": self.known_at}


def _of_purchase(record, quote, acceptance):
    """WIR-005: whether a record belongs to this one purchase. It is one of its records, or it names one."""
    own = {digest(quote), digest(acceptance), quote["request_digest"], quote.get("extensions", {}).get("order/1", {}).get("order_digest")} - {None}
    return digest(record) in own or any(record.get(name) in own for name in ("request_digest", "quote_digest", "acceptance_digest", "order_digest"))


def _carries(record, extension):
    return extension in record.get("critical_extensions", ())


def reach(extension, quote, acceptance, record):
    """WIR-005: whether the rules of a critical extension apply to this record because of the purchase, because of the record itself, or not at all."""
    if _of_purchase(record, quote, acceptance) and (_carries(quote, extension) or _carries(acceptance, extension)):
        return "purchase"
    return "record" if _carries(record, extension) else "nothing"


def may_replace(extension, quote, acceptance, signed, loses):
    """WIR-005: whether everybody in loses has agreed for this purchase. These are the people from whom the replaced rules take money, a right or a protection,
    or to whom they give a duty. signed holds the verified records that they signed."""
    mine = [record for record in [quote, acceptance, *signed] if _of_purchase(record, quote, acceptance)]
    carried = {digest(record) for record in mine if _carries(record, extension)}
    agreed = {record[SIGNER[record["type"]]] for record in mine if _carries(record, extension) or carried & {value for value in record.values() if isinstance(value, str)}}
    return set(loses) <= agreed


def check_replaced(extension, quote, acceptance, signed, loses):
    if not may_replace(extension, quote, acceptance, signed, loses):
        raise Refused("NOT_AUTHORIZED", "the extension takes something from somebody who has not agreed")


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
    paid = [pair for pair in manifest["payment"] if pair["rail"] != "none"]
    if not free and paid and request["payment"] and not any(pair in paid for pair in request["payment"]):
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


def late_charge(quote, first, answer):
    """WIR-034: whether an answer and the first accepted record show that the provider asks for money after its delivery time."""
    due = instant(first["recorded_at"]) + datetime.timedelta(seconds=quote["terms"]["deliver_within_seconds"])
    return first["state"] == "accepted" and first["revision"] == "1" and instant(answer["issued_at"]) >= due and sum(charges(quote, answer)) > 0


def check_reply(quote, acceptance, record, data=None, answer=None):
    """WIR-050 and WIR-036 for an operation, an answer or a receipt, after the signatures. data holds the answer bytes, and answer the one that the caller holds."""
    caller = record["audience" if record["type"] == "wwap.answer" else "caller"]
    if (caller, record["operation_key"]) != (acceptance["caller"], acceptance["operation_key"]) or not names(record["acceptance_digest"], acceptance):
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
        if sum(int(p["amount"]) for p in record["payees"]) != charged[2]:
            raise Refused("BINDING_MISMATCH", "payees do not add up")
        if answer is not None and (record["answer_digest"] is None or not names(record["answer_digest"], answer)):
            raise Refused("BINDING_MISMATCH", "the receipt names another answer")
        left = {}
        for row, limit in zip(quote["terms"]["payees"], charges(quote, answer)):
            pair = row["identity"], row["role"]
            left[pair] = left.get(pair, 0) + limit
        for row in record["payees"]:
            pair = row["identity"], row["role"]
            if pair not in left or int(row["amount"]) > left[pair]:
                raise Refused("BINDING_MISMATCH", "a payee exceeds its share")
            left[pair] -= int(row["amount"])
        if (record["revision"] == "1") != (record["previous"] is None):
            raise Refused("BINDING_MISMATCH", "first revision")
    if record["type"] == "wwap.operation":
        state, paid = record["state"], int(quote["price"]["amount"]) > 0
        if (record["answer_digest"] is not None) != (state == "ready") or (record["code"] is not None and state in ("accepted", "ready")):
            raise Refused("BINDING_MISMATCH", "members that do not fit the state")
        apart = state == "failed" and quote["record_keeper"] != quote["issuer"]  # the provider never sent its answer
        if paid and state in ("ready", "failed") and record["receipt_digest"] is None and not apart:
            raise Refused("BINDING_MISMATCH", "a final state needs a receipt")


def answer_counts(quote, answer, beside):
    """WIR-050: whether an answer that passed check_reply counts. beside holds the operations and receipts that the caller has for the same acceptance, and they passed it too."""
    return any(names(item["answer_digest"], answer) and (item["state"] == "ready" if item["type"] == "wwap.operation" else item["issuer"] == quote["record_keeper"] and int(item["charged"]["amount"]) > 0)
               for item in beside if item["answer_digest"])


def check_quote(request, quote, at, assets):
    """What a caller checks before it accepts, after the signatures. assets comes from the manifest."""
    for name, wanted in (("issuer", request["audience"]), ("caller", request["caller"]), ("service_id", request["service_id"])):
        if quote[name] != wanted:
            raise Refused("BINDING_MISMATCH", name)
    if not names(quote["request_digest"], request):
        raise Refused("BINDING_MISMATCH", "another request")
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
    keeper = RAILS[quote["rail"]]["record_keeper"]
    if keeper == "provider" and quote["record_keeper"] != quote["issuer"] or keeper == "neither the provider nor the caller" and quote["record_keeper"] in (quote["issuer"], quote["caller"]):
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
    if (acceptance["audience"], acceptance["caller"]) != (quote["issuer"], quote["caller"]) or not names(acceptance["quote_digest"], quote):
        raise Refused("BINDING_MISMATCH", "audience, caller or quote")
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

    other has the rows of WIR-055 for everything else that this caller has here, and payments what it paid with wwap.payment."""

    def __init__(self, quotes, balance=None, other=(), payments=()):
        self.quotes = {digest(quote): quote for quote in quotes}
        self.balance, self.other, self.payments = balance, list(other), list(payments)
        self.operations = {}
        self.nonces = set()
        self.delegations = {}  # by key: every delegation that came with an acceptance
        self.sequences, self.revocations = {}, {}  # by identity: what came as evidence of a question
        self.identity = quotes[0]["issuer"] if quotes else None  # a provider. A record keeper sets its own

    def _fresh(self, record, at):
        if abs(instant(record["issued_at"]) - instant(at)) > SKEW or (record["caller"], record["nonce"]) in self.nonces:
            raise Refused("NOT_CURRENT", "lookup")
        self.nonces.add((record["caller"], record["nonce"]))

    def _quoted(self, acceptance):
        """WIR-013: the quote that an acceptance names, whatever algorithm its digest has. Return the digest under which it is kept."""
        return next((kept for kept, quote in self.quotes.items() if names(acceptance["quote_digest"], quote)), None)

    def _late(self, found, at):
        """What the passing of time alone changes. For a record keeper it is nothing."""

    def _open(self, found, at):
        """WIR-055: for a record keeper an operation is open while an amount is set aside."""
        return found["still"] > 0

    def _enter(self, scope, acceptance, at, delegation, **more):
        """Set the price aside, within the limits of a working key and the balance."""
        quote = self.quotes[self._quoted(acceptance)]
        price, unit = int(quote["price"]["amount"]), {name: quote["price"][name] for name in ("asset_id", "exponent")}
        if delegation is not None and price:
            known = self.delegations.setdefault(delegation["key"]["key_id"], {})
            known[digest(delegation)] = delegation
            current = {name: item for name, item in known.items() if instant(at) < instant(item["expires_at"])}
            entries = [entry for entry in (delegated_limit(item, quote) for item in current.values()) if entry]
            total = sum(o["charged"] + o["still"] for o in self.operations.values() if o["signers"] & set(current) and o["unit"] == unit)
            if int(acceptance["max_total"]["amount"]) > min(int(e["max_per_operation"]) for e in entries) or total + price > min(int(e["max_total"]) for e in entries):
                raise Refused("NOT_AUTHORIZED", "delegated total")
        if self.balance is not None:
            if price > self.balance:
                raise Refused("FUNDS_NOT_AVAILABLE")
            self.balance -= price
        self.operations[scope] = {"acceptance_digest": digest(acceptance), "acceptance": acceptance, "quote": self._quoted(acceptance), "delegation": delegation and digest(delegation), "order": None,
                                  "signers": {digest(delegation)} if delegation else set(), "state": "accepted", "unit": unit, "charged": 0, "still": price, "last": instant(at), **more}

    def _signed_too(self, found, delegation):
        """WIR-022: another key signed the same acceptance. Nothing new is set aside, but the operation counts for this key too."""
        if delegation is not None:
            self.delegations.setdefault(delegation["key"]["key_id"], {})[digest(delegation)] = delegation
            found["signers"].add(digest(delegation))

    def _bar(self, scope, acceptance_digest, at):
        """WIR-040 and WIR-054: a refusal for an acceptance that was never recorded."""
        self.operations[scope] = {"acceptance_digest": acceptance_digest, "quote": None, "delegation": None, "order": None, "signers": set(),
                                  "state": "refused", "unit": None, "charged": 0, "still": 0, "last": instant(at)}
        return self.operations[scope]

    def _book(self, found, charged, at):
        """Charge this much of what is set aside and free the rest."""
        if self.balance is not None:
            self.balance += found["still"] - charged
        found.update(charged=charged, still=0, last=instant(at))
        found.pop("issued", None)  # a previous receipt no longer describes this decision

    def _issued(self, quote, acceptance, stored, state):
        """The exercises name the records actually issued at a decision when a later step needs their digests."""
        issued = {}
        for record in stored:
            kind = record["type"]
            if kind not in ("wwap.operation", "wwap.answer", "wwap.receipt") or kind in issued or record["issuer"] != self.identity:
                raise Refused("BINDING_MISMATCH", "unexpected stored record")
            check_reply(quote, acceptance, check_record(record, kind))
            if record.get("state", state) != state:
                raise Refused("BINDING_MISMATCH", "stored operation state")
            issued[kind] = digest(record)
        for record in stored:
            for name in ("answer", "receipt"):
                if name + "_digest" in record and record[name + "_digest"] != issued.get("wwap." + name):
                    raise Refused("BINDING_MISMATCH", "stored records disagree")
        return issued

    def sign_again(self, record, at):
        """WIR-038: a stored operation, answer or receipt of this party gets a new signature after a change of keys, however old it is. Its digest stays."""
        found = next((o for o in self.operations.values() if o["acceptance_digest"] == record.get("acceptance_digest")), None)
        original = found and found.get("issued", {}).get(record["type"])
        if not original or digest(record) != original:
            raise Refused("BINDING_MISMATCH", "not a stored record of this party")
        return original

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
            rows += [("other", item["digest"], {"type": "wwap.payment", "digest": item["digest"], "open": dict(item["amount"], amount="0")})
                     for item in self.payments if record["since"] is not None and instant(item["booked_at"]) >= instant(record["since"])]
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

    lost, announced, missing, backup = None, None, None, None  # WIR-053: the restored backup, the manifest that says so, the decisions that it lacks, and the last backup

    def _find(self, record, acceptance_digest):
        scope = (record["audience"], record["caller"], record["operation_key"])
        found = self.operations.get(scope)
        if found and acceptance_digest != found["acceptance_digest"] and not (found.get("acceptance") and names(acceptance_digest, found["acceptance"])):
            raise Refused("OPERATION_KEY_CONFLICT")
        return scope, found

    def accept(self, acceptance, at, delegation=None):
        scope, found = self._find(acceptance, digest(acceptance))
        if found:
            self._late(found, at)
            self._signed_too(found, delegation)
            return found["state"]
        kept = self._quoted(acceptance)
        if kept is None:
            raise Refused("BINDING_MISMATCH", "unknown quote")
        quote = self.quotes[kept]
        if self.lost and instant(quote["issued_at"]) <= self.lost:
            raise Refused("QUOTE_EXPIRED", "issued before decisions were lost")
        if self._incomplete(at) and int(quote["price"]["amount"]):
            raise Refused("BUSY", "a record keeper without its records takes no new money")
        if any(o["quote"] == kept and o["state"] != "refused" for o in self.operations.values()):
            raise Refused("OPERATION_KEY_CONFLICT", "the quote was already accepted")
        check_acceptance(quote, acceptance, at, delegation)
        self._enter(scope, acceptance, at, delegation, due=instant(at) + datetime.timedelta(seconds=quote["terms"]["deliver_within_seconds"]),
                    keep=datetime.timedelta(seconds=quote["terms"]["retain_seconds"]))
        return "accepted"

    def _late(self, found, at):
        """WIR-034: an operation without a stored answer fails when the delivery time has passed. In state unknown the effect can still have taken place, but nothing is charged for it any more."""
        if found and not self._waits(found, at) and instant(at) >= found.get("due", instant(at) + DAY) and not found.get("stored"):
            if found["state"] == "accepted":
                self._end(found, "failed", at)
            elif found["state"] == "unknown" and found["still"]:
                self._book(found, 0, at)

    def _open(self, found, at):
        return found["state"] in ("accepted", "unknown") or found["state"] == "ready" and instant(at) < found["last"] + found["keep"]

    def _end(self, found, state, at, answer=None):
        charged = sum(charges(self.quotes[found["quote"]], answer)) if state == "ready" else 0
        if charged and not found.get("stored") and instant(at) >= found["due"]:
            raise Refused("NOT_AUTHORIZED", "the answer was not stored in time")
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

    def show_receipt(self, record, at):
        """WIR-038: the receipt that the reply to this lookup contains."""
        self._fresh(record, at)
        return {"receipt": self._find(record, record["acceptance_digest"])[1].get("receipt")}

    def _price(self, found):
        """The price, when this provider keeps the payment record itself, and the price when somebody else keeps it."""
        quote = self.quotes.get(found["quote"])
        price = int(quote["price"]["amount"]) if quote else 0
        return (price, 0) if quote and quote["record_keeper"] == self.identity else (0, price)

    def _replace(self, scope, found):
        """Another version of this operation takes the place of the one that the books hold, together with its money."""
        used = lambda one: one["charged"] - one.get("returned", 0) + one["still"] if one else 0
        if self.balance is not None:
            self.balance += used(self.operations.get(scope)) - used(found)
        self.operations.pop(scope, None)
        if found:
            self.operations[scope] = found

    def back_up(self, at):
        self.backup = {scope: dict(found) for scope, found in self.operations.items()}

    def restore(self, at, keep=None):
        """WIR-053: a backup comes back. It is the last one, or with keep one that holds only the operations with these keys.

        behind is what the provider had decided later about an operation of the backup. It is there when more than the backup shows can have happened."""
        self.lost, held = instant(at), dict(self.operations)
        old = {scope: dict(found) for scope, found in held.items() if scope[2] in keep} if keep is not None else {scope: dict(found) for scope, found in self.backup.items()}
        for scope, found in held.items():
            self._replace(scope, old.get(scope))
        self.missing = {scope: found for scope, found in held.items() if scope not in old}
        for scope, found in old.items():
            found["before"] = True
            if found["state"] in ("accepted", "unknown") or found["state"] != "refused" and self._price(found)[0]:
                found["behind"] = held[scope]

    def rebuild(self, at):
        """The provider has found the missing decisions again in its payment records."""
        for scope, found in [*self.missing.items(), *((scope, found["behind"]) for scope, found in self.operations.items() if "behind" in found)]:
            self._replace(scope, dict(found, before=True))
        self.missing = None

    def _waits(self, found, at):
        """WIR-053: nothing new for this operation before the parties have shown what they hold."""
        return "behind" in found and self._incomplete(at)

    def _check(self, found, record, kind):
        if record is not None:
            check_reply(self.quotes[found["quote"]], found["acceptance"], check_record(record, kind))

    def _new(self, found, at, newest=None, answer=None, *, ready=False):
        """WIR-053: whether the provider may decide something new about this operation. newest is what another record keeper shows when it is asked."""
        if self._waits(found, at) or newest is None and "before" in found and self._price(found)[1]:
            raise Refused("BUSY", "more can have happened than these books show")
        self._check(found, answer, "wwap.answer")
        if newest is not None:
            receipt = check_record(newest, "wwap.receipt")
            # A release and an accepted zero charge have the same amounts (WIR-034, 041).
            check_reply(self.quotes[found["quote"]], found["acceptance"], receipt,
                        answer=answer if ready or int(receipt["charged"]["amount"]) else None)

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

    def give_back(self, record, lookup, at, receipt=None):
        """A party shows the last operation record that this provider signed, with the quote and the acceptance. lookup shows who that is."""
        self._fresh(lookup, at)
        scope = (record["issuer"], record["caller"], record["operation_key"])
        if (lookup["operation_key"], lookup["acceptance_digest"]) != (record["operation_key"], record["acceptance_digest"]):
            raise Refused("BINDING_MISMATCH", "a lookup for another operation")
        if lookup["caller"] != record["caller"]:
            raise Refused("NOT_AUTHORIZED", "shown by somebody who is no party of this operation")
        if record["receipt_digest"] and (receipt is None or not names(record["receipt_digest"], receipt)):
            raise Refused("BINDING_MISMATCH", "without the receipt that it names")
        if scope in (self.missing or ()):
            self._replace(scope, dict(self.missing.pop(scope), state=record["state"], before=True))
        elif "behind" in self.operations.get(scope, ()):
            found = {name: value for name, value in self.operations[scope].items() if name != "behind"}
            if receipt is not None and int(receipt["revision"]) > found.get("revision", 0):
                found.update(receipt=digest(receipt), revision=int(receipt["revision"]), **{name: int(receipt[member]["amount"]) for name, member in (("charged", "charged"), ("returned", "returned"), ("still", "still_chargeable"))})
            if record["state"] != found["state"] and found["state"] in ("accepted", "unknown"):
                found.update(state=record["state"], last=instant(record["recorded_at"]), still=0 if record["state"] in ("ready", "failed") else found["still"])
            self._replace(scope, found)
        return self._find({**record, "audience": record["issuer"]}, record["acceptance_digest"])[1]["state"]

    def sign_again(self, record, at):
        """WIR-029: after a change of keys the same quote gets a new signature, and its digest stays."""
        if record["type"] != "wwap.quote":
            return super().sign_again(record, at)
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

    def store(self, operation_key, at, answer=None):
        """The provider has stored its signed answer. It has not charged or sent anything yet."""
        found = self._by_key(operation_key, at)
        self._new(found, at, answer=answer)
        if answer is not None:
            found["stored_answer"] = answer
        found["stored"] = found["state"] in ("accepted", "unknown") and instant(at) < found["due"]
        return found["state"]

    def _by_key(self, operation_key, at):
        found = next((found for scope, found in self.operations.items() if scope[2] == operation_key), None)
        if not found:
            raise Refused("OPERATION_NOT_FOUND")
        self._late(found, at)
        return found

    def _signs(self, found, receipt):
        """The provider keeps the payment record itself and signs this revision of the receipt."""
        if receipt is not None:
            found.pop("issued", None)
            found.update(receipt=digest(receipt), revision=int(receipt["revision"]))

    def finish(self, operation_key, state, at, answer=None, receipt=None, newest=None, stored=()):
        found = self._by_key(operation_key, at)
        if state not in {"accepted": ("ready", "failed", "unknown"), "unknown": ("ready", "failed")}.get(found["state"], ()):
            raise Refused("BINDING_MISMATCH", "state change")
        if state == "ready" and answer is None:
            answer = found.get("stored_answer")
        self._new(found, at, newest, answer, ready=state == "ready")
        issued = self._issued(self.quotes[found["quote"]], found["acceptance"], stored, state) if stored else {}
        self._end(found, state, at, answer)
        self._signs(found, receipt)
        found["issued"] = issued
        return state

    def refund(self, operation_key, amount, at, receipt=None, newest=None):
        """The provider wants the caller to have this much back in total. Return what goes back now."""
        found = self._by_key(operation_key, at)
        self._new(found, at, newest)
        moves = max(0, int(amount) - (int(newest["returned"]["amount"]) if newest else found.get("returned", 0)))
        if moves:
            found["returned"] = int(amount)
            self._signs(found, receipt)
            if self.balance is not None:
                self.balance += moves
        return {"returns": str(moves)}

    def charge_refused(self, operation_key, at, newest=None, refusal=None):
        """WIR-034: another record keeper has refused the charge with NOT_AUTHORIZED, which alone changes nothing. newest is its newest receipt, and refusal its signed operation in state refused, when the provider holds them."""
        found = self._by_key(operation_key, at)
        self._check(found, newest, "wwap.receipt")
        self._check(found, refusal, "wwap.operation")
        if refusal and (refusal["issuer"] != self.quotes[found["quote"]]["record_keeper"] or refusal["state"] != "refused"):
            raise Refused("BINDING_MISMATCH", "not the refusal of the record keeper")
        if refusal and found["state"] in ("accepted", "unknown") and not (newest and int(newest["charged"]["amount"])):
            self._end(found, "failed", at)
        return found["state"]


class RecordKeeper(Books):
    """WIR-034, 038, 041, 054, 055 and 057: what a record keeper that is not the provider decides. acceptance is the signed record.

    The state is accepted while an amount is set aside or was charged, and refused after the key was barred.
    place is what every copy of these books shares: a list with one note, or an empty one. A real place replaces the note in one step or under a lock.
    notes are the notes that these books wrote, and noted holds the books at the last of them, with the books at the one before."""

    def __init__(self, quotes, identity, balance=None, other=()):
        super().__init__(quotes, balance, other)
        self.identity, self.stopped = identity, False
        self.notes = [{"number": 0, "digest": raw_digest(b"")}]  # the first note, before the first change
        self.place, self.noted = list(self.notes), [self._books()] * 2

    def copy(self):
        """WIR-053: an exact copy of the storage, which writes its notes to the same place."""
        twin = copy.deepcopy(self)
        twin.place = self.place
        return twin

    def _books(self):
        return copy.deepcopy((self.operations, self.balance, self.delegations))

    def _write(self):
        """The note of the last change is written, and from now on the books can be shown as they are."""
        self.place[:] = self.notes[-1:]
        self.noted = [self.noted[1], self._books()]

    def _stop(self):
        """Another copy has gone on, or the note is gone. What has no note of these books is taken back."""
        self.stopped, (self.operations, self.balance, self.delegations) = True, copy.deepcopy(self.noted[1])

    def crash(self, at):
        """The last change was stored, and its note was never written."""
        self.place[:], self.noted = self.notes[-2:-1], self.noted[:1] * 2

    def start(self, at):
        """WIR-053: after a start the record keeper compares the note with its own."""
        self.stopped = False
        if self.place != self.notes[-1:]:
            if self.place and self.place[0] in self.notes:
                self._write()
            else:
                self._stop()
        self._works()

    def lose_note(self, at):
        self.place.clear()

    def _works(self):
        if self.stopped:
            raise Refused("BUSY", "the note is not one of these books")

    def _changed(self, what):
        """WIR-053: the change is stored, and no reply has left yet. The note is replaced only when the place still holds the one that these books wrote last."""
        if self.place != self.notes[-1:]:
            self._stop()
        self._works()
        self.notes.append({"number": self.notes[-1]["number"] + 1, "digest": raw_digest(canonical(what))})
        self._write()

    def _enter(self, scope, acceptance, at, delegation, **more):
        super()._enter(scope, acceptance, at, delegation, **more)
        self._changed({"reserve": digest(acceptance)})

    def _bar(self, scope, acceptance_digest, at):
        found = super()._bar(scope, acceptance_digest, at)
        self._changed({"bar": acceptance_digest})
        return found

    def _book(self, found, charged, at):
        super()._book(found, charged, at)
        # A charge of zero and a refusal both free the entire hold. They are different decisions.
        self._changed({"acceptance": found["acceptance_digest"], "state": found["state"], "at": at,
                       "answer": found.get("answer"), "payees": [str(p) for p in found["payees"]]})

    def _signed_too(self, found, delegation):
        super()._signed_too(found, delegation)
        if delegation is not None:
            self._changed({"key": digest(delegation)})

    def open_operations(self, record, at, room=1024, evidence=()):
        self._works()
        return super().open_operations(record, at, room, evidence)

    def _scope(self, acceptance):
        return acceptance["audience"], acceptance["caller"], acceptance["operation_key"]

    def _find(self, acceptance):
        """While the record keeper is stopped, it answers only about an operation that it finds."""
        scope = self._scope(acceptance)
        found = self.operations.get(scope)
        if not found:
            self._works()
        if found and found["acceptance_digest"] != digest(acceptance):
            raise Refused("OPERATION_KEY_CONFLICT")
        return scope, found

    def view(self, acceptance):
        """What the current receipt says. After a refusal of something that was never set aside there is no receipt."""
        found = self._find(acceptance)[1]
        money = lambda amount: found["unit"] and {**found["unit"], "amount": str(amount)}
        moved = {"charge_until": found["due"].strftime("%Y-%m-%dT%H:%M:%SZ")} if found["still"] and found.get("moved") else {}
        return {"state": found["state"], "charged": money(found["charged"]), "still_chargeable": money(found["still"]), "payees": [str(x) for x in found.get("payees", ())], **moved}

    def reserve(self, acceptance, at, delegation=None, order=None, stored=()):
        """Set the price aside for the provider. The provider can begin when it holds this receipt."""
        self._works()
        found = self.operations.get(self._scope(acceptance))
        if found and found["state"] == "refused":
            if found["acceptance_digest"] != digest(acceptance):
                raise Refused("NOT_AUTHORIZED", "closed")
            return None  # WIR-033: the recorded refusal
        scope, found = self._find(acceptance)
        if found:
            return self._signed_too(found, delegation)
        kept = self._quoted(acceptance)
        quote = check_record(self.quotes[kept], "wwap.quote", EXTENSIONS + ("order/1",))
        if any(record["record_keeper"] != self.identity for record in (quote, order) if record):
            raise Refused("BINDING_MISMATCH", "the quote or the order names another record keeper")
        sells = quote.get("extensions", {}).get("order/1")
        if sells and (order is None or not names(sells["order_digest"], order)):
            raise Refused("BINDING_MISMATCH", "the quote sells another order")
        quoted_files(quote, order)
        if any(o["quote"] == kept and o["state"] != "refused" for o in self.operations.values()):
            raise Refused("OPERATION_KEY_CONFLICT", "the quote was already accepted")
        check_acceptance(quote, acceptance, at, delegation)
        issued = self._issued(quote, acceptance, stored, "accepted")
        if stored and (set(issued) != {"wwap.receipt"} or stored[0]["still_chargeable"] != quote["price"]):
            raise Refused("BINDING_MISMATCH", "not the receipt for this reservation")
        self._enter(scope, acceptance, at, delegation, order=order, issued=issued, payees=[0] * len(quote["terms"]["payees"]),
                    due=instant(acceptance["expires_at"]) + datetime.timedelta(seconds=quote["terms"]["deliver_within_seconds"]))

    def charge(self, acceptance, at, answer=None):
        """The provider sends its signed answer. The same answer again changes nothing. Without answer it asks for the whole price."""
        self._works()
        found = self._find(acceptance)[1]
        if found and found["state"] == "accepted" and not found["still"]:
            return
        if not found or found["state"] == "refused" or instant(at) >= found["due"]:
            raise Refused("NOT_AUTHORIZED", "closed, nothing set aside or too late")
        quote = self.quotes[found["quote"]]
        if answer is not None:
            check_reply(quote, acceptance, check_record(answer, "wwap.answer"))
        found["payees"] = charges(quote, answer)
        found["answer"] = digest(answer) if answer else None
        self._book(found, sum(found["payees"]), at)

    def close(self, acceptance, at, provider_agrees=False):
        """acceptance stands for the scope and the digest in the close. The close itself needs no other record."""
        scope, found = self._find(acceptance)
        if not found:
            self._bar(scope, digest(acceptance), at)
        else:
            self._refuse(found, at, provider_agrees)

    def _refuse(self, found, at, provider_agrees=False):
        """WIR-054: free what is set aside, once the provider agrees or its time has passed."""
        if not self.stopped and found["still"] and (provider_agrees or instant(at) >= found["due"]):
            found["state"] = "refused"
            self._book(found, 0, at)

    def pause(self, begins, at, acceptance=None):
        """WIR-057: begins and at are two notes in a row. With acceptance the pause has ended for this operation alone, because its records came back."""
        self._works()
        length, end = instant(at) - instant(begins), instant(at)
        for found in [self._find(acceptance)[1]] if acceptance else self.operations.values():
            if length <= LONGEST_SILENCE or "due" not in found or instant(begins) > found["due"] or instant(begins) < found.get("back", instant(begins)):
                continue
            more = "hour" not in found or end - found["hour"] >= DAY  # the hour comes at most once in 86,400 seconds
            found.update(due=found["due"] + length + more * AFTER_A_PAUSE, moved=True, hour=end if more else found["hour"])
            if acceptance:
                found["back"] = end
            self._changed({"pause": found["acceptance_digest"], "until": str(found["due"])})

    def lookup(self, record, at):
        """WIR-038: a party of the operation can ask. Nobody else learns that it exists. WIR-054: a lookup of the provider also frees what it can no longer charge."""
        self._fresh(record, at)
        for (provider, caller, _), found in self.operations.items():
            if found["acceptance_digest"] == record["acceptance_digest"] and record["caller"] in {provider, caller} | named(found["order"]):
                return self._refuse(found, at) if record["caller"] == provider else None
        self._works()
        raise Refused("OPERATION_NOT_FOUND")


def check_list(question, reply, revocations=(), sequence="0"):
    """WIR-055: whether a list answers this question, whether its issuer applies the caller's last change of keys, and how to ask on."""
    for name, wanted in (("issuer", question["audience"]), ("caller", question["caller"]), ("nonce", question["nonce"])):
        if reply[name] != wanted:
            raise Refused("BINDING_MISMATCH", name)
    for item in reply["operations"]:
        if reply["issuer"] not in (item["provider"], item["record_keeper"]):
            raise Refused("BINDING_MISMATCH", "the issuer is not a party to the operation")
        if item["order_digest"] is None and reply["caller"] not in (item["caller"], item["provider"]):
            raise Refused("BINDING_MISMATCH", "the operation does not concern the requester")
    digests = [item["acceptance_digest"] for item in reply["operations"]] + [item["digest"] for item in reply["other"]]
    if (reply["more"] and not digests) or any(item <= (question["after"] or "") for item in digests):
        raise Refused("BINDING_MISMATCH", "not after the last digest")
    listed = set(reply["revocations"])
    applied = int(reply["identity_sequence"]) >= int(sequence) and all(
        instant(item["effective_at"]) <= instant(reply["recorded_at"]) and
        any(digest(item, algorithm) in listed for algorithm in ALGORITHMS) for item in revocations)
    return {"change_applied": applied, "ask_after": max(digests) if reply["more"] else None}


def set_aside(quote, acceptance, records):
    """WIR-041: what the caller has spent, still holds back and can use again. A bad record changes nothing."""
    total, price = int(acceptance["max_total"]["amount"]), int(quote["price"]["amount"])
    receipts, refused, errors = {}, False, []
    answers = {digest(r, algorithm): r for r in records if r["type"] == "wwap.answer" and _good(quote, acceptance, r)
               for algorithm in ALGORITHMS}
    for record in records:
        try:
            check_reply(quote, acceptance, record, answer=answers.get(record.get("answer_digest")))
        except Refused as error:
            errors.append(error.code)
            continue
        if record["type"] == "wwap.receipt":
            receipts[digest(record)] = record
        elif record["type"] == "wwap.operation" and (record["state"] == "refused" and record["issuer"] == quote["record_keeper"] or price == 0 and record["state"] in ("ready", "failed", "refused")):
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


def _good(quote, acceptance, record):
    try:
        check_reply(quote, acceptance, record)
    except Refused:
        return False
    return True


def _not_free(amounts):
    charged, returned, still = amounts
    spent = charged - returned
    return spent + still, spent


def receipt_lines(receipts):
    """WIR-036: the amounts of the receipts that keep the rules, those that another one follows, and how many were refused."""
    # WIR-013. An earlier receipt can be named in several ways. Count it once.
    other_names = {digest(record, algorithm): name for name, record in receipts.items()
                   for algorithm in ALGORITHMS if algorithm != "shake256-512"}
    amounts, by_revision = {}, {}
    for name, record in receipts.items():
        amounts[name] = [int(record[n]["amount"]) for n in ("charged", "returned", "still_chargeable")]
        by_revision.setdefault(int(record["revision"]), []).append(name)

    def fits(earlier, later):
        paid, back, held = amounts[earlier]
        charged, returned, still = amounts[later]
        return (receipts[earlier]["receipt_id"] == receipts[later]["receipt_id"] and
                charged >= paid and returned >= back and charged + still <= paid + held)

    good, followed, wrong = {}, set(), 0
    for revision in sorted(by_revision):
        newest = [name for name in good if name not in followed]
        gap = bool(newest) and not any(int(receipts[n]["revision"]) == revision - 1 for n in newest)
        for name in by_revision[revision]:
            previous = receipts[name]["previous"]
            previous = other_names.get(previous, previous)
            if previous in receipts and (int(receipts[previous]["revision"]) + 1 != revision or not fits(previous, name)):
                wrong += 1
                continue
            if previous in good:
                followed.add(previous)
            elif gap:
                possible = [n for n in newest if fits(n, name)]
                if not possible:
                    wrong += 1
                    continue
                if len(possible) == 1:
                    followed.add(possible[0])
            good[name] = amounts[name]
    return good, followed, wrong


def convert(amount, exponent, target):
    """WIR-042: an amount written with another exponent, or a refusal. Nothing is ever rounded."""
    shift = target - exponent
    value, rest = (int(amount) * 10 ** shift, 0) if shift >= 0 else divmod(int(amount), 10 ** -shift)
    if rest or len(str(value)) > 38:
        raise Refused("ASSET_MISMATCH", "not exact in the target unit")
    return str(value)


class Balance:
    """WIR-059: what one owner has at a party without a book. payments came from outside and can be taken back until a date."""

    def __init__(self, free):
        self.free, self.payments, self.returns, self.debts, self.lost = int(free), {}, {}, {}, 0

    @staticmethod
    def _final(payment, at):
        return payment["reversible_until"] is not None and instant(at) >= instant(payment["reversible_until"])

    def tick(self, at):
        """Money waits until the rule of the rail lets nobody take it back."""
        for payment in self.payments.values():
            payment["final"] = self._final(payment, at)
            if payment["final"]:
                self._let(payment)

    def _let(self, payment):
        self.free, payment["waits"] = self.free + payment["waits"], 0

    def paid_in(self, payment, waits, at):
        if payment["digest"] not in self.payments:
            self.payments[payment["digest"]] = {**payment, "left": int(payment["amount"]), "waits": int(payment["amount"])}
            if not waits:
                self._let(self.payments[payment["digest"]])
            self.tick(at)

    def let_use(self, payment, at):
        """The party carries the risk from now on."""
        self._let(self.payments[payment])

    def spend(self, amount, at):
        if int(amount) > self.free:
            raise Refused("FUNDS_NOT_AVAILABLE")
        self.free -= int(amount)

    def taken_back(self, paper, at):
        """A timely return lowers what waits, then what is free. The owner owes the rest up to the unreturned part of the payment."""
        if paper["name"] in self.returns:
            if self.returns[paper["name"]] != paper:
                raise Refused("OPERATION_KEY_CONFLICT")
            return
        payment, amount = self.payments.get(paper["for"]), int(paper["amount"])
        if payment is None:
            raise Refused("BINDING_MISMATCH", "nothing is known of this payment")
        # The signed time determines who bears the loss. Only the current balance can pay.
        late = self._final(payment, paper.get("issued_at", at))
        counts = 0 if late else min(amount, payment["left"])
        waited = min(counts, payment["waits"])
        paid = min(counts - waited, self.free)
        payment.update(left=payment["left"] - counts, waits=payment["waits"] - waited)
        self.free, self.lost, self.returns[paper["name"]], self.debts[paper["digest"]] = self.free - paid, self.lost + amount - counts, paper, counts - waited - paid

    def collect(self, at):
        """The party takes what the owner owes from money that became free later."""
        for paper, owed in self.debts.items():
            paid = min(owed, self.free)
            self.free, self.debts[paper] = self.free - paid, owed - paid

    def view(self):
        """lost is what the party carries alone. listed are the rows of WIR-055: payments that can still be taken back, and returns for which the owner owes something."""
        return {"free": str(self.free), "waits": str(sum(p["waits"] for p in self.payments.values())), "owes": str(sum(self.debts.values())), "lost": str(self.lost),
                "listed": [{"digest": d, "open": str(x)} for d, x in sorted([(d, p["waits"]) for d, p in self.payments.items() if p["left"] and not p["final"]] + [(d, owed) for d, owed in self.debts.items() if owed])]}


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
    named = set(_texts([value for name, value in body.items() if name not in ("input", "content", "objects")]))
    for item in body.get("objects", ()):
        if raw_digest(unb64(item)) not in named:
            raise Refused("BINDING_MISMATCH", "no record of the message names this object")
    if reply and operation == "quote":
        sells, order = body["record"].get("extensions", {}).get("order/1"), next((item for item in body["with"] if item.get("type") == "wwap.order"), None)
        if sells and (order is None or not names(sells["order_digest"], order)):
            raise Refused("BINDING_MISMATCH", "the order is missing")
        files = quoted_files(body["record"], order)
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
