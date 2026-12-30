#!/usr/bin/env python3
"""Write the WWAP Mesh test vectors: python3 standard/tools/make_mesh_vectors.py

All data is invented, and every key here is public. Only the group copies has real signatures. The others have placeholders in an
unknown suite, because the core vectors test signatures. Expected decisions are written by hand, and digests, roots and bundles are
computed here in a second way, without wwap_mesh.py.
"""
import copy
import hashlib
import json
import os

import make_core_vectors as base
import wwap_core as core
from wwap_core import HERE, b64, canonical, digest, raw_digest

OUT = os.path.join(HERE, "vectors", "mesh")
SIGNED = {"signatures": [{"suite": "urn:example:form-only/1", "key_id": "k" + "0" * 32, "value": "AAAA"}]}
OK = {"accepted": True}
NONE = {"identity_records": [], "delegations": [], "revocations": []}


def refused(code):
    return {"error": code}


FORM, WRONG, LATE, NOT_YOU, UNKNOWN, MISSING, BUSY, LARGE, UNWANTED, ABSENT = map(refused, (
    "MALFORMED", "BINDING_MISMATCH", "NOT_CURRENT", "NOT_AUTHORIZED", "UNSUPPORTED_CRITICAL", "EVIDENCE_MISSING", "BUSY", "TOO_LARGE", "NOT_WANTED", "NOT_HELD"))


def write(group, about, cases, records=None):
    assert len({c["id"] for c in cases}) == len(cases), group
    head = {"document": "WWAP-MESH", "document_version": 1, "group": group, "about": about}
    named = ' "records": {\n' + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in records.items()) + "\n },\n" if records else ""
    text = json.dumps(head, indent=1)[:-2] + ",\n" + named + ' "cases": [\n' + ",\n".join("  " + json.dumps(c) for c in cases) + "\n ]\n}\n"
    json.loads(text)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, group + ".json"), "w", encoding="utf-8") as file:
        file.write(text)
    print(f"{group}: {len(cases)} cases")


def case(name, rules, expect, note=None, /, **given):
    return {"id": name, "requirements": ["MSH-%03d" % n for n in rules], **({"note": note} if note else {}), **given, "expect": expect}


def story(name, rules, steps, note=None, /, **given):
    return {"id": name, "requirements": ["MSH-%03d" % n for n in rules], **({"note": note} if note else {}), **given, "steps": steps}


def step(do, expect=OK, **given):
    return {"do": do, **given, "expect": expect}


def name(text):
    return raw_digest(("mesh vector " + text).encode())


def day(n, hour=12, minute=0, second=0):
    """n days after 22 December 2026."""
    month, date, year = 12, 22 + n, 2026
    for size, following in ((31, 1), (31, 2), (28, 3), (31, 4), (30, 5)):
        if date > size:
            month, date, year = following, date - size, 2027
        else:
            break
    return f"{year}-{month:02d}-{date:02d}T{hour:02d}:{minute:02d}:{second:02d}Z"


NOON = 1797940800  # seconds at 2026-12-22T12:00:00Z
A, B, C, D, NODE, OTHER = (name(x) for x in ("agent a", "agent b", "agent c", "agent d", "node", "other node"))


def key(kind, value):
    """MSH-002, computed here and not in the reference."""
    return hashlib.shake_256(b"shake256-512\x00wwap.key/1\x00" + kind.encode() + b"\x00" + value.encode()).digest(64).hex()


def full(kind, value):
    return key(kind, value) + "/512"


def life(n=0, revision=None, withdrawn=False, days=90):
    return {"revision": str(NOON + n * 86400 if revision is None else revision), "withdrawn": withdrawn, "issued_at": day(n), "expires_at": day(n + days)}


def node(n=0, issuer=NODE, **k):
    r = {"type": "wwap.node", "version": 1, "issuer": issuer, "mesh": "public", "at": [{"binding": "https", "address": "https://192.0.2.10:8443", "pins": [name("tls key")]}],
         "region": "68/5", "listed": True, "roles": ["mailbox"], "profiles": ["wwap:mesh-node/1"], "log_days": 0, "place": "IS", **life(n), **SIGNED}
    return {**r, **k}


def listing(n=0, issuer=A, **k):
    r = {"type": "wwap.listing", "version": 1, "issuer": issuer, "listing_id": "pumps", "topics": ["/ops/cryo"], "kind": "answer", "title": "Help with cryogenic pumps", "summary": "",
         "nodes": [NODE], "manifest": None, "price": {"asset_id": "fiat:EUR", "exponent": 2, "amount": "500"}, "payment": [], "availability": "open", "languages": ["de", "en"], "places": ["DE-BY", "IS"],
         "evidence": [], "facts": {}, **life(n), **SIGNED}
    return {**r, **k}


def held(n=0, issuer=NODE, kind="set", of=None, count=3, **k):
    r = {"type": "wwap.held", "version": 1, "issuer": issuer, "of": {"kind": kind, "name": of}, "root": name("root"), "count": str(count), "size": None, "from": "0", "to": str(count), "state": "held",
         **life(n), **SIGNED}
    return {**r, **k}


def feed(n=0, **k):
    return {**{"type": "wwap.feed", "version": 1, "issuer": A, "feed_id": "works", "count": "0", "root": raw_digest(b""), **life(n), **SIGNED}, **k}


def notice(issuer=B, subject=name("answer"), **k):
    return {**{"type": "wwap.notice", "version": 1, "issuer": issuer, "subject": subject, "kind": "disputed", "replacement": None, "applies_from": None, "reason": "See the feed", "issued_at": day(0), **SIGNED}, **k}


def witness(subjects, **k):
    return {**{"type": "wwap.witness", "version": 1, "witness_id": "w1", "issuer": B, "subjects": sorted(subjects), "recorded_at": day(0), **SIGNED}, **k}


def card(**k):
    peer = lambda i: {"id": name("node %d" % i), "at": [{"binding": "https", "address": "https://192.0.2.%d:8443" % i}]}
    return {**{"type": "wwap.card", "version": 1, "mesh": "public", "expires_at": day(90), "peers": [peer(10), peer(11)]}, **k}


def find(region=None, **k):
    r = {"type": "wwap.find", "version": 1, "issuer": None, "audience": None, "mesh": "public", "region": region or full("topic", "/ops/cryo"), "types": [], "after": None, "limit": 64, "bytes": 262144,
         "wait": 0, "sign": False, "nonce": "b7Jq2mK9sYw4tXc6vR1nLg", "issued_at": day(1)}
    return {**r, **k}


def part(question):
    rule = question.get("extensions", {}).get("filter/1")
    return raw_digest(canonical([question["mesh"], question["region"], question["types"], rule]))[13:29]


def found(question, records=(), **k):
    items = [{"name": digest(r), "type": r["type"], "size": str(len(canonical(r)))} for r in records]
    return {**{"type": "wwap.found", "version": 1, "issuer": NODE, "query": digest(question), "as_of": day(1), "region": "/0", "covers": True, "items": items, "next": f"o1.{len(items)}.{part(question)}", "more": False, "near": []}, **k}


FRAME = core.frame(38, {"note": "a message"})


def parcel(**k):
    return {**{"type": "wwap.parcel", "version": 1, "to": A, "expires_at": day(20), "frame": b64(FRAME), "file": None, "seal": None}, **k}


def book_record(**k):
    """The first record of a book with two writers, four members and no standby members (LDG-001)."""
    rules = {"entries_per_day": 1000, "accounts_per_day": 10, "opens_with": [], "prices": [], "compare_above": [], "reversible": [], "owed_for_seconds": 2592000, "witnesses": [], "witnesses_needed": 1, "limits": [], "readers": [], "document": None}
    return {**{"type": "wwap.book", "version": 1, "book": None, "previous": None, "term": "0", "ledger_version": 1, "issuer": A, "writers": [A, B], "members": sorted([A, B, C, D]), "quorum": 3, "gather_seconds": 10, "pulse_seconds": 60, "silent_seconds": 900,
               "keep_seconds": 34560000, "standby": None, "standby_quorum": None, "replace_seconds": None, "rescue_seconds": None, "rescue": None, "rules": rules, "carried": None, "enter_by": None, "nonce": "n0", "issued_at": day(0), **SIGNED}, **k}


def consent(issuer, record, **k):
    return {**{"type": "wwap.book-consent", "version": 1, "issuer": issuer, "book_record": digest(record), "issued_at": day(1), **SIGNED}, **k}


def cosign(issuer, statement, subject, book, start, term="0", epoch="0", **k):
    return {**{"type": "wwap.cosign", "version": 1, "issuer": issuer, "book": book, "term": term, "epoch": epoch, "statement": statement, "subject": digest(subject), **start, "ready_from": None, "issued_at": day(0), **SIGNED}, **k}


GUARDED = {"standby_quorum": 9, "replace_seconds": 604800, "rescue_seconds": 259200}  # with 13 standby members


def without(record, *names_):
    return {k: v for k, v in record.items() if k not in names_}


def numbers(count):
    return [raw_digest(b"%d" % i) for i in range(count)]


# 3 Names, keys and the tree
def names():
    record = node()
    raw = canonical(record).hex()
    write("names", "An object in hexadecimal, or a pattern that is repeated, and the name under which it was asked for.", [
        case("bytes", [1], {"object": "bytes"}, name=raw_digest(b"WWAP"), bytes=b"WWAP".hex()), case("record", [1], {"object": "record"}, name=digest(record), bytes=raw),
        case("record-with-other-signatures", [1], {"object": "record"}, name=digest(record), bytes=canonical({**record, "signatures": SIGNED["signatures"] * 2}).hex()),
        case("record-with-one-changed-member", [1], WRONG, name=digest(record), bytes=canonical({**record, "log_days": 1}).hex()),
        case("record-with-a-space", [1], WRONG, "A record is sent as its canonical bytes", name=digest(record), bytes=raw.replace("7b", "7b20", 1)),
        case("other-bytes", [1], WRONG, name=raw_digest(b"WWAP"), bytes=b"WWAQ".hex()),
        case("largest-object", [1, 5], {"object": "bytes"}, name=raw_digest(b"A" * 262144), bytes={"repeat": "41", "times": 262144}),
        case("one-byte-too-many", [1, 5], LARGE, name=raw_digest(b"A" * 262145), bytes={"repeat": "41", "times": 262145}), case("no-bytes", [1], FORM, name=raw_digest(b""), bytes=""), case("one-byte", [1], {"object": "bytes"}, name=raw_digest(b"W"), bytes=b"W".hex())])


def copies():
    """Real signatures of public test keys. One that is known and did not change is taken from the present file."""
    start = base.first("mesh node", 1, ["mesh-node"], None)
    me = digest(start)
    grant = base.sign({"type": "wwap.delegation", "version": 1, "delegation_id": "mesh-1", "identity": me, "identity_sequence": "0", "key": base.key("mesh-work")["entry"], "purposes": ["mesh"],
                       "limits": [], "not_before": day(0), "expires_at": day(60)}, "mesh-node")
    both = base.sign(node(issuer=me), "mesh-node", "mesh-work")
    stranger = base.sign(node(issuer=me), "mesh-stranger")
    later = base.sign(node(1, issuer=me), "mesh-work")
    known = {}
    if os.path.exists(os.path.join(OUT, "copies.json")):
        with open(os.path.join(OUT, "copies.json"), "rb") as file:
            for r in core.parse_file(file.read())["records"].values():
                known.update({(digest(r), s["key_id"]): s["value"] for s in r["signatures"]})
    for record, signers in base.PENDING:
        for item, who in zip(record["signatures"], signers):
            item["value"] = base._signature((core.signed_bytes(record), who, known.get((digest(record), item["key_id"]))))
    base.PENDING.clear()
    (own, work), odd = both["signatures"], stranger["signatures"][0]
    broken = lambda item: {**item, "value": ("B" if item["value"][0] == "A" else "A") + item["value"][1:]}
    make = lambda *items: {**both, "signatures": list(items)}
    records = {"identity": start, "delegation": grant, "good": make(work), "foreign-first": make(odd, work), "identity-key-broken": make(broken(own), work), "work-key-broken": make(own, broken(work)),
               "all-broken": make(broken(own), broken(work)), "foreign-only": make(odd), "unknown-suite": make({"suite": "urn:example:future-suite/1", "key_id": "k" + "7" * 32, "value": "AAAA"}, work), "another": later,
               "made-up-suite": make({"suite": "urn:example:made-up/1", "key_id": work["key_id"], "value": "AAAA"})}
    w, o = work["key_id"], own["key_id"]
    f = lambda what, listed, expect: case(what, [1], expect, copies=listed, evidence=["identity", "delegation"], at=day(2))
    write("copies", "Copies of one record from several holders. key_ids are those of the signatures that a node keeps and passes on. The order of the signatures is free and is that of their first good copy here.", [
        f("good-copy", ["good"], {"key_ids": [w]}), f("a-stranger-added-a-signature", ["foreign-first"], {"key_ids": [w]}), f("one-signature-is-spoiled", ["identity-key-broken"], {"key_ids": [w]}),
        f("each-copy-is-spoiled-elsewhere", ["identity-key-broken", "work-key-broken"], {"key_ids": [w, o]}), f("signature-in-an-unknown-suite-of-nobody", ["unknown-suite"], {"key_ids": [w]}), f("made-up-suite-under-the-right-key", ["made-up-suite", "good"], {"key_ids": [w]}),
        f("nothing-good-is-left", ["all-broken"], refused("SIGNATURE_INVALID")), f("only-a-foreign-signature", ["foreign-only"], MISSING),
        f("a-good-copy-helps", ["all-broken", "good"], {"key_ids": [w]}), f("copies-of-two-records", ["good", "another"], WRONG)], records)


def keys():
    cases = [case("topic", [2], {"key": "0aed49aafa0ed2322a26bbbd8f9bc4d10b8934757d2a7061b696da02a4a966f9e90934e43259a7ed2693806c4b65dc89822266286733fae68fe267ec53edce00"}, kind="topic", value="/ops/cryo")]
    cases += [case(what, [2], {"key": key(kind, value)}, kind=kind, value=value) for what, kind, value in (
        ("longer-topic", "topic", "/ops/cryogenic"), ("role", "topic", "/wwap/directory"), ("identity", "id", NODE), ("same-value-as-object", "object", NODE), ("same-value-as-recipient", "to", NODE))]
    first = {"type": "wwap.identity", "version": 1, "sequence": "0", "identity": None, "previous": None, "keys": [], "threshold": 1, "next": None, "nonce": "n", "issued_at": day(0), **SIGNED}
    book = name("book")
    checkpoint = {"type": "wwap.checkpoint", "version": 1, "book": book, "writer": A, **SIGNED}
    consent = {"type": "wwap.book-consent", "version": 1, "issuer": A, "book_record": name("next term"), "issued_at": day(0), **SIGNED}
    many = [name("subject %d" % i) for i in range(17)]
    r = lambda what, record, pairs, **more: cases.append(case(what, [2], {"keys": pairs}, record=record, **more))
    r("first-identity-record", first, [["id", digest(first)]])
    r("later-identity-record", {**first, "identity": A, "sequence": "1"}, [["id", A]])
    r("delegation", {"type": "wwap.delegation", "version": 1, "identity": A, **SIGNED}, [["id", A]])
    r("node-with-two-roles", node(roles=["directory", "mailbox"]), [["id", NODE], ["topic", "/wwap/directory"], ["topic", "/wwap/mailbox"]])
    r("role-that-is-a-uri", node(roles=["urn:example:printer"]), [["id", NODE]])
    r("role-with-a-full-stop", node(roles=["a.b"]), [["id", NODE]])
    r("listing-with-common-prefixes", listing(topics=["/ops/cryo/pumps", "/ops/cryo/valves"]), [["id", A], ["topic", "/ops/cryo"], ["topic", "/ops/cryo/pumps"], ["topic", "/ops/cryo/valves"]])
    r("feed", feed(), [["id", A]])
    r("notice", notice(), [["id", B], ["object", name("answer")]])
    r("held-file", held(kind="file", of=name("file"), size="786432"), [["object", name("file")]])
    r("held-set", held(), [["object", name("root")]])
    r("witness-of-two", witness([A, B]), [["object", x] for x in sorted([A, B])])
    r("witness-of-16", witness(many[:16]), [["object", x] for x in sorted(many[:16])])
    r("witness-of-17-is-not-listed", witness(many), [])
    r("checkpoint", checkpoint, [["object", book]])
    r("consent", consent, [["object", book]], book=book)
    r("parcel", parcel(), [["to", A]])
    for topic, prefixes in (("/ops/cryo", ["/ops/cryo"]), ("/a/b-2/c", ["/a/b-2", "/a/b-2/c"]), ("/ops/xn--mnchen-3ya", ["/ops/xn--mnchen-3ya"]), ("/ops/" + 63 * "a", ["/ops/" + 63 * "a"]),
                            ("/1/2/3/4/5/6/7/8", ["/1/2", "/1/2/3", "/1/2/3/4", "/1/2/3/4/5", "/1/2/3/4/5/6", "/1/2/3/4/5/6/7", "/1/2/3/4/5/6/7/8"])):
        cases.append(case(f"topic-{topic[:16]}", [2, 11], {"listed_under": prefixes}, topic=topic))
    for what, topic in (("one-component", "/ops"), ("no-solidus-at-the-start", "ops/cryo"), ("capital-letter", "/Ops/cryo"), ("hyphen-first", "/ops/-x"), ("hyphen-last", "/ops/x-"), ("empty-component", "/ops//x"),
                        ("solidus-at-the-end", "/ops/cryo/"), ("component-of-64", "/ops/" + 64 * "a"), ("nine-components", "/1/2/3/4/5/6/7/8/9"), ("another-script", "/ops/m\u00fcnchen"), ("line-feed", "/ops/cryo\n")):
        cases.append(case(f"topic-{what}", [11], FORM, topic=topic))
    before = listing(topics=["/ops/cryo/pumps", "/ops/heat"])
    cases += [case("keys-that-a-revision-dropped", [35], {"old_keys": [["topic", "/ops/cryo/pumps"], ["topic", "/ops/heat"]]}, earlier=before, record=listing(1, topics=["/ops/cryo"])),
              case("no-key-was-dropped", [35], {"old_keys": []}, earlier=before, record=listing(1, topics=["/ops/cryo/pumps", "/ops/heat", "/ops/zinc"]))]
    write("keys", "Keys in hexadecimal. keys lists kind and value of every key of a record, topics last. The records here show members only and are not complete. book is the name of the book, which a consent does not contain. old_keys are those of the earlier revision that the record does not have.", cases)


def regions():
    k = key("topic", "/ops/cryo")  # 0aed: 0000 1010 1110 1101
    cases = [case(f"region-{i}", [3], {"bits": bits}, text=text) for i, (text, bits) in enumerate((("/0", 0), ("8/1", 1), ("68/5", 5), ("0a8/9", 9), (k + "/512", 512)))]
    cases += [case(f"refused-{what}", [3], FORM, text=text) for what, text in (
        ("empty", ""), ("no-bits", "/"), ("digit-for-no-bits", "0/0"), ("no-digit", "/1"), ("unused-bit-is-set", "69/5"), ("leading-zero", "68/05"), ("space", "68/6 "), ("capital", "6A/8"), ("no-solidus", "68"),
        ("above-512", "0" * 129 + "/513"), ("too-many-digits", "680/5"), ("sign", "68/+5"))]
    cases += [case(f"first-{bits}-bits", [3], {"region": text}, key=k, bits=bits) for bits, text in ((0, "/0"), (1, "0/1"), (5, "08/5"), (8, "0a/8"), (9, "0a8/9"))]
    pairs = (("same", "68/5", "68/5", 5, True), ("inside", "0a8/9", "08/5", 5, True), ("around", "08/5", "0a8/9", 5, False), ("whole-space", "68/5", "/0", 0, True), ("differ-in-the-last-bit", "68/5", "60/5", 4, False),
             ("differ-in-the-first-bit", "8/1", "0/1", 0, False), ("wider-one-counts", "6/3", "68/5", 3, False), ("nothing-in-common", "f/4", "0a8/9", 0, False), ("three-in-common", "b/4", "a8/8", 3, False))
    cases += [case(what, [3], {"shared_bits": n, "a_inside_b": yes}, a=a, b=b) for what, a, b, n, yes in pairs]
    cases += [case(f"neighbour-{i}-of-68", [32], {"region": text}, own="68/5", neighbour=i) for i, text in enumerate(("8/1", "0/2", "4/3", "7/4", "60/5"))]
    write("regions", "68/5 is every key that begins with 01101. The neighbour i has the same first i bits and the opposite bit after them.", cases)


def tree(items):
    """MSH-004 a second time: the root, and all tiles of all levels as bytes."""
    level, levels = [bytes.fromhex(x[13:]) for x in items], []
    while True:
        tiles = [b"".join(level[i:i + 16]) for i in range(0, len(level), 16)] or [b""]
        levels.append(tiles)
        level = [bytes.fromhex(raw_digest(t)[13:]) for t in tiles]
        if len(level) == 1:
            return "shake256-512:" + level[0].hex(), levels


def roots():
    cases = [case(f"{count}-names", [4], {"root": tree(numbers(count))[0]}, count=count) for count in (0, 1, 2, 15, 16, 17, 255, 256, 257, 4097)]
    assert cases[0]["expect"]["root"].startswith("shake256-512:664a24e4da324b8b")
    write("roots", "The names of the list are the raw-bytes digests of the decimal texts 0, 1, 2 and so on.", cases)


def the_path(count, index):
    out = b""
    for tiles in tree(numbers(count))[1]:
        index //= 16
        out += tiles[index]
    return out


def paths():
    cases = [case(f"path-of-{i}-in-{n}", [4], {"tiles": the_path(n, i).hex()}, count=n, index=i) for n, i in ((1, 0), (16, 15), (17, 16), (257, 256))]
    items, top = numbers(257), tree(numbers(257))[0]
    good = {"name": items[16], "index": 16, "count": 257, "tiles": the_path(257, 16).hex(), "root": top}
    f = lambda what, expect, **change: cases.append(case(what, [4], expect, **{**good, **change}))
    f("good", OK)
    f("one-name", OK, name=items[0], index=0, count=1, tiles=the_path(1, 0).hex(), root=tree(numbers(1))[0])
    f("another-name", WRONG, name=items[17])
    f("another-position", WRONG, index=17)
    f("position-behind-the-end", WRONG, index=257)
    f("another-root", WRONG, root=items[0])
    f("count-with-another-depth", WRONG, count=256)
    f("a-tile-is-missing", WRONG, tiles=the_path(257, 16)[:-128].hex())
    f("bytes-are-left", WRONG, tiles=(the_path(257, 16) + b"\x00").hex())
    changed = bytearray(the_path(257, 16))
    changed[1024] ^= 1
    f("a-tile-was-changed", WRONG, tiles=bytes(changed).hex())
    write("paths", "The names of the list are those of the group roots. tiles is the path in hexadecimal, bottom first.", cases)


def earlier_roots():
    pairs = ((0, 0), (0, 5), (1, 1), (1, 17), (15, 16), (16, 16), (16, 17), (17, 257), (200, 257), (255, 256), (256, 257), (257, 257), (4096, 4097))
    cases = [case(f"{old}-of-{new}", [4], {"continues": True}, shorter=old, longer=new, root=tree(numbers(old))[0]) for old, new in pairs]
    cases += [case("another-list", [4, 13], {"continues": False}, shorter=200, longer=257, root=tree(numbers(199))[0]), case("longer-than-the-longer", [4], WRONG, shorter=17, longer=16, root=tree(numbers(17))[0])]
    write("earlier-roots", "Whether a list of longer names continues one with this root and shorter names. The names are those of the group roots.", cases)


def files():
    def f(what, size):
        data = b"A" * size
        parts = [raw_digest(data[i:i + 262144]) for i in range(0, size, 262144)]
        return case(what, [5], {"name": raw_digest(data), "root": tree(parts)[0], "count": str(len(parts)), "size": str(size)}, bytes={"repeat": "41", "times": size})
    write("files", "A file that repeats one byte, and what a holder states about it.", [f("one-piece", 262144), f("two-pieces", 262145), f("three-pieces", 700000)])


def feeds():
    seen = lambda n: {"count": str(n), "root": tree(numbers(n))[0]}
    f = lambda what, old, new, missing, expect, at=day(2), **k: case(what, [13], expect, seen=old, head=feed(count=str(new), root=tree(numbers(new))[0], **k), names=new, missing=missing, at=at)
    says = lambda continues, gaps, warn: {"continues": continues, "missing": gaps, "warn": warn}
    write("feeds", "seen is the head up to which the reader has applied every notice. names is the number of notices in the new list, named as in the group roots. missing are the positions that no holder returned. kept has the other heads of this feed that the reader has.", [
        f("head-is-withdrawn", seen(3), 20, [], says(True, [], True), withdrawn=True),
        {**f("head-is-contradicted", seen(3), 20, [], says(True, [], True)), "kept": [feed(count="20", root=tree(numbers(20))[0], expires_at=day(80))]}, f("nothing-new", seen(3), 3, [], says(True, [], False)), f("first-reading", seen(0), 20, [], says(True, [], False)), f("continues", seen(3), 20, [], says(True, [], False)),
        f("one-notice-is-withheld", seen(3), 20, [7], says(True, [7], True)), f("first-new-notice-is-withheld", seen(3), 20, [3], says(True, [3], True)), f("missing-but-applied-before", seen(8), 20, [7], says(True, [], False)),
        f("another-history", {"count": "3", "root": tree(numbers(4))[0]}, 20, [], says(False, [], True)), f("shorter-than-before", seen(20), 3, [], says(False, [], True)),
        {**f("later-head-after-a-contradiction", seen(3), 20, [], says(False, [], True)), "note": "It continues only one of the two heads with one revision, so the feed ends here",
         "kept": [feed(count="10", root=tree(numbers(9) + last)[0], revision=str(NOON - 5)) for last in (numbers(10)[9:], [name("another notice")])]},
        case("tiles-of-another-head", [13], WRONG, seen=seen(3), head=feed(count="20", root=tree(numbers(21))[0]), names=20, missing=[], at=day(2)), f("head-has-expired", seen(3), 20, [], says(True, [], True), day(90))])


# 4 and 5 Records and their slots
def forms():
    cases = []

    def group(kind, good, *bad):
        """Accepted records first, and then the same record with one fault each."""
        for what, record, rule in good:
            cases.append(case(f"{kind}-{what}", [rule], OK, record=record, expected_type="wwap." + kind))
        for what, record, rule, expect in bad:
            cases.append(case(f"{kind}-refused-{what}", [rule], expect, record=record, expected_type="wwap." + kind))

    at = lambda binding, address, *pins: {"at": [{"binding": binding, "address": address, "pins": list(pins)}]}
    addresses = (("https-name-and-path", at("https", "https://node.example/a/b")), ("https-ipv6", at("https", "https://[2001:db8::10]:8443")), ("quic", at("https-quic", "https://192.0.2.10")),
                 ("websocket", at("frame-websocket", "wss://node.example")), ("stream", at("frame-stream", "tls://192.0.2.10:9754")), ("mailbox", at("mailbox", OTHER)),
                 ("bundles", at("bpv7", "dtn://" + NODE.replace(":", ".") + "/msg")), ("unknown-binding", at("urn:example:pigeon/1", "coop-7")))
    wrong = (("path-that-ends-with-a-solidus", at("https", "https://node.example/a/")), ("query", at("https", "https://node.example/a?b")), ("other-scheme", at("https", "http://node.example")),
             ("path-of-a-stream", at("frame-stream", "tls://node.example/a")), ("mailbox-that-is-no-identity", at("mailbox", "node.example")), ("space", at("urn:example:pigeon/1", "coop 7")), ("empty-address", at("urn:example:pigeon/1", "")),
             ("five-pins", at("https", "https://node.example", *numbers(5))))
    group("node", [("good", node(), 8), ("nothing-but-a-name", node(at=[], region=None, roles=[], profiles=[], place=None), 8), ("eight-locators", node(at=node()["at"] * 8), 8), ("withdrawn", node(at=[], region=None, withdrawn=True), 7), ("not-listed", node(listed=False), 8),
                   ("private-mesh", node(mesh=base.ident("mesh")), 8), ("role-with-a-uri", node(roles=["urn:example:printer"]), 61), ("unknown-extension", node(extensions={"urn:example:note": "x"}), 61)] + [(w, node(**a), 57) for w, a in addresses],
          ("nine-locators", node(at=node()["at"] * 9), 8, FORM), ("region", node(region="69/5"), 3, FORM), ("without-listed", without(node(), "listed"), 8, FORM), ("roles-not-sorted", node(roles=["mailbox", "directory"]), 8, FORM), ("profile-without-a-number", node(profiles=["wwap:mesh-node"]), 8, FORM),
          ("log-days", node(log_days=3651), 8, FORM), ("place-in-small-letters", node(place="is"), 8, FORM), ("another-member", node(note="x"), 8, FORM), ("member-missing", without(node(), "place"), 8, FORM), ("no-signature", without(node(), "signatures"), 8, FORM),
          ("withdrawn-with-an-address", node(region=None, withdrawn=True), 8, WRONG), ("withdrawn-with-a-region", node(at=[], withdrawn=True), 8, WRONG), ("withdrawn-and-not-listed", node(at=[], region=None, withdrawn=True, listed=False), 8, WRONG), ("revision-above-the-time", node(revision=str(NOON + 1)), 6, FORM),
          ("more-than-90-days", node(expires_at=day(90, 12, 0, 1)), 7, FORM), ("ends-at-its-beginning", node(expires_at=day(0)), 7, FORM), ("short-withdrawal", node(at=[], region=None, withdrawn=True, expires_at=day(89)), 7, FORM),
          ("unknown-critical-extension", node(extensions={"urn:example:note": "x"}, critical_extensions=["urn:example:note"]), 8, UNKNOWN), ("another-type", listing(), 8, WRONG), *((w, node(**a), 57, FORM) for w, a in wrong))
    group("listing", [("good", listing(), 10), ("little", listing(price=None, languages=[], places=[], title="T"), 10), ("low-revision-and-short-life", listing(revision="1", expires_at=day(1)), 6),
                      ("facts", listing(facts={"urn:example:seats": 40, "urn:example:colour": "blue"}), 10), ("evidence", listing(evidence=[{"kind": "wwap.observation", "digest": d} for d in sorted(numbers(2))]), 10),
                      ("32-facts", listing(facts={"urn:example:%d" % i: i for i in range(32)}), 10), ("payment", listing(payment=[{"rail": "wwap-ledger", "record_keeper": B}]), 10), ("title-of-200-characters", listing(title="\u00fc" * 200), 10), ("withdrawn", listing(withdrawn=True), 7)],
          ("no-topic", listing(topics=[]), 10, FORM), ("five-topics", listing(topics=["/ops/" + c for c in "abcde"]), 10, FORM), ("topics-not-sorted", listing(topics=["/ops/cryo", "/ops/a"]), 10, FORM), ("reserved-topic", listing(topics=["/wwap/directory"]), 11, FORM),
          ("title-of-201-characters", listing(title="\u00fc" * 201), 10, FORM), ("no-node", listing(nodes=[]), 10, FORM), ("availability", listing(availability="soon"), 10, FORM), ("place-with-a-street", listing(places=["DE-Main Street"]), 10, FORM),
          ("evidence-not-sorted", listing(evidence=[{"kind": "wwap.observation", "digest": d} for d in sorted(numbers(2), reverse=True)]), 10, FORM), ("fact-with-a-list", listing(facts={"urn:example:seats": [40]}), 10, FORM),
          ("fact-with-an-unknown-form-of-name", listing(facts={"Seats": 40}), 10, FORM), ("33-facts", listing(facts={"urn:example:%d" % i: i for i in range(33)}), 10, FORM), ("fact-of-257-characters", listing(facts={"urn:example:a": "a" * 257}), 10, FORM))
    file = lambda **k: held(kind="file", of=name("file"), **{"size": "524289", **k})
    group("held", [("set", held(), 12), ("delivered", held(count=1, state="delivered"), 12), ("part-of-a-file", file(to="1"), 12), ("last-piece", file(**{"from": "2"}), 12), ("book", held(kind="book", of=name("book"), to="2"), 12)],
          ("no-position", file(**{"from": "1", "to": "1"}), 12, WRONG), ("behind-the-end", file(to="4"), 12, WRONG), ("count-of-a-file", file(size="786433"), 12, WRONG), ("file-without-size", file(size=None), 12, WRONG), ("file-without-name", {**file(), "of": {"kind": "file", "name": None}}, 12, WRONG),
          ("book-with-size", held(kind="book", of=name("book"), size="1"), 12, WRONG), ("set-with-name", held(of=name("file")), 12, WRONG), ("part-of-a-set", held(to="2"), 12, WRONG), ("set-from-one", held(**{"from": "1"}), 12, WRONG),
          ("delivered-file", file(state="delivered"), 12, WRONG), ("two-names-delivered", held(count=2, state="delivered"), 12, WRONG), ("kind", held(kind="disk", of=name("file")), 12, FORM))
    group("feed", [("empty", feed(), 13), ("good", feed(count="3", root=tree(numbers(3))[0]), 13)], ("count", feed(count=3), 13, FORM), ("without-name", without(feed(), "feed_id"), 13, FORM))
    many = sorted(numbers(1025))
    group("witness", [("one", witness([A]), 14), ("largest", witness(many[:1024]), 14)], ("nothing", witness([]), 14, FORM), ("too-many", witness(many), 14, FORM), ("not-sorted", {**witness([]), "subjects": sorted([A, B], reverse=True)}, 14, FORM), ("twice", {**witness([]), "subjects": [A, A]}, 14, FORM))
    peer = card()["peers"][0]
    group("card", [("good", card(), 15), ("eight-peers", card(peers=[peer] * 8), 15), ("mailbox", card(peers=[{"id": A, "at": [{"binding": "mailbox", "address": NODE}]}]), 15)], ("nine-peers", card(peers=[peer] * 9), 15, FORM), ("no-peer", card(peers=[]), 15, FORM),
          ("no-address", card(peers=[{"id": A, "at": []}]), 15, FORM), ("signed", {**card(), **SIGNED}, 15, FORM), ("pins", card(peers=[{"id": A, "at": node()["at"]}]), 15, FORM))
    signed = find(issuer=B, audience=NODE, sign=True, **SIGNED)
    rule = lambda value, critical=("filter/1",): find(types=["wwap.listing"], extensions={"filter/1": value}, critical_extensions=list(critical))
    fact = lambda op, value: {"facts": [{"name": "urn:example:seats", "op": op, "value": value}]}
    group("find", [("anonymous", find(), 18), ("signed", signed, 18), ("only-near", {**find(), "region": None}, 18), ("goes-on", find(after="o1.17." + part(find())), 19), ("largest", find(limit=256, bytes=1048576, wait=50), 18), ("filter", rule({"kinds": ["answer"]}), 40),
                   ("filter-with-every-member", rule({"kinds": ["answer"], "availability": ["limited", "open"], "places": ["DE-BY"], "languages": ["de"], "evidence": ["wwap.observation"], "issuers": [A], "max_price": listing()["price"], **fact("ge", 40)}), 40)],
          ("issuer-without-signature", without(signed, "signatures"), 18, WRONG), ("signature-without-issuer", {**find(), **SIGNED}, 18, WRONG), ("issuer-without-audience", {**signed, "audience": None}, 18, WRONG), ("region", find("68/05"), 18, FORM),
          ("limit-zero", find(limit=0), 18, FORM), ("limit-257", find(limit=257), 18, FORM), ("bytes", find(bytes=1048577), 18, FORM), ("wait-51", find(wait=51), 18, FORM), ("types-not-sorted", find(types=["wwap.node", "wwap.feed"]), 18, FORM), ("after", find(after="17"), 19, FORM),
          ("filter-not-critical", rule({"kinds": ["answer"]}, ()), 40, FORM), ("empty-filter", rule({}), 40, FORM), ("filter-with-another-member", rule({"colour": ["blue"]}), 40, FORM), ("filter-not-sorted", rule({"kinds": ["module", "answer"]}), 40, FORM), ("text-has-no-order", rule(fact("le", "a")), 40, FORM),
          ("unknown-critical-extension", find(extensions={"urn:example:x": 1}, critical_extensions=["urn:example:x"]), 18, UNKNOWN))
    q, near = find(), {"id": OTHER, "at": [{"binding": "https", "address": "https://198.51.100.7"}], "region": "0a/8"}
    placed = lambda *spots: {"extensions": {"placement/1": list(spots)}, "critical_extensions": ["placement/1"]}
    none, paid, open_ = {"status": "none", "payer": None, "amount": None}, {"status": "paid", "payer": B, "amount": listing()["price"]}, {"status": "unknown", "payer": None, "amount": None}
    three = [listing(), listing(issuer=B), listing(issuer=C)]
    group("found", [("empty", found(q), 19), ("signed", found(q, **SIGNED), 19), ("without-a-region-of-its-own", found(q, region=None, covers=False), 19), ("near", found(q, near=[near, {**near, "id": D, "region": None}]), 19), ("placement", found(q, three, **placed(none, paid, open_)), 19)],
          ("region-is-missing", without(found(q), "region"), 19, FORM), ("bad-region", found(q, region="69/5"), 3, FORM), ("near-17", found(q, near=[{**near, "id": n} for n in numbers(17)]), 19, FORM), ("near-without-address", found(q, near=[{**near, "at": []}]), 19, FORM), ("near-with-a-bad-region", found(q, near=[{**near, "region": "0b/7"}]), 3, FORM), ("next", found(q, next="o1.1"), 19, FORM),
          ("placement-not-for-each", found(q, three, **placed(none, paid)), 19, WRONG), ("paid-by-nobody", found(q, three[:1], **placed({**paid, "payer": None})), 19, WRONG), ("payer-without-payment", found(q, three[:1], **placed({**none, "payer": B})), 19, WRONG),
          ("placement-not-critical", found(q, three[:1], extensions={"placement/1": [none]}), 19, FORM))
    big = {"name": name("frame"), "root": name("root"), "count": "2", "size": "300000"}
    filler = lambda size: core.frame(38, {"x": "A" * (size - 12 - 8)})
    group("parcel", [("frame", parcel(), 45), ("largest-frame", parcel(frame=b64(filler(190000))), 45), ("smallest-file", parcel(frame=None, file={**big, "count": "1", "size": "190001"}), 45), ("file", parcel(frame=None, file=big), 45), ("longer-than-the-record-inside", parcel(frame=b64(core.frame(41, {"evidence": NONE, "records": [listing(expires_at=day(10))], "objects": [], "receipt": False}))), 45), ("sealed", parcel(frame=b64(b"sealed bytes"), seal="x-wing/1"), 45)],
          ("frame-and-file", parcel(file=big), 45, WRONG), ("neither", parcel(frame=None), 45, WRONG), ("count-of-the-file", parcel(frame=None, file={**big, "count": "1"}), 45, WRONG), ("not-a-frame", parcel(frame=b64(b"a message")), 45, FORM), ("one-byte-too-many", parcel(frame=b64(filler(190001))), 45, FORM),
          ("another-member", parcel(note="x"), 45, FORM), ("file-that-fits-into-the-frame", parcel(frame=None, file={**big, "count": "1", "size": "190000"}), 45, FORM), ("signed", {**parcel(), **SIGNED}, 45, FORM), ("another-type", card(), 45, WRONG), ("another-version", parcel(version=2), 45, refused("UNSUPPORTED_RECORD")))
    lists = lambda count: [{"issuer": issuer, "listing_id": "stop"} for issuer in sorted(numbers(count))]
    left = lambda critical=(), **k: found(q, extensions={"left-out/1": {"count": "3", "lists": lists(2), **k}}, **({"critical_extensions": list(critical)} if critical else {}))
    group("found", [("left-out", left(), 66), ("left-out-without-a-list", left(lists=[]), 66)],
          ("left-out-is-zero", left(count="0"), 66, FORM), ("left-out-is-critical", left(("left-out/1",)), 66, FORM), ("left-out-with-a-name", left(names=[A]), 66, FORM), ("left-out-with-nine-lists", left(lists=lists(9)), 66, FORM), ("left-out-with-lists-in-another-order", left(lists=lists(2)[::-1]), 66, FORM))
    reach = lambda *uris, critical=(): {"extensions": {"contact/1": list(uris)}, **({"critical_extensions": list(critical)} if critical else {})}
    ways = ("mailto:reports@example.org", "tel:+4930123456", "https://example.org/reports", "urn:example:office-7")
    group("node", [("contact", node(**reach(*ways)), 67), ("contact-of-250-characters", node(**reach("https://example.org/" + "b" * 230)), 67)], ("contact-with-five-ways", node(**reach(*ways, "tel:+4930123457")), 67, FORM), ("contact-is-empty", node(**reach()), 67, FORM), ("contact-without-a-scheme", node(**reach("reports@example.org")), 67, FORM),
          ("contact-with-a-space", node(**reach("tel:+49 30 123456")), 67, FORM), ("contact-of-251-characters", node(**reach("a" * 32 + ":" + "b" * 218)), 67, FORM), ("contact-is-critical", node(**reach(ways[0], critical=("contact/1",))), 67, FORM))
    plan = {"name": name("refusals"), "root": name("root"), "count": "2", "size": "262145"}
    stop = lambda value=plan, more=(ways[0],), critical=(), **k: listing(**{"kind": "module", "summary": "Listings with malware. Tested by hand, for 90 days",
                                                                             "extensions": {"refusal-list/1": value, **({"contact/1": list(more)} if more else {})}, **({"critical_extensions": list(critical)} if critical else {}), **k})
    group("listing", [("contact", listing(**reach(ways[0])), 67), ("refusal-list", stop(), 70), ("empty-refusal-list", stop(None), 70), ("refusal-list-of-the-largest-size", stop({**plan, "size": "16777216", "count": "64"}), 70), ("withdrawn-refusal-list", stop(None, (), summary="", withdrawn=True), 70)],
          ("refusal-list-without-contact", stop(more=()), 70, FORM), ("refusal-list-without-criteria", stop(summary=""), 70, FORM), ("refusal-list-of-another-kind", stop(kind="answer"), 70, FORM), ("refusal-list-is-too-large", stop({**plan, "size": "16777217", "count": "65"}), 70, FORM),
          ("refusal-list-with-another-count", stop({**plan, "count": "1"}), 70, WRONG), ("refusal-list-is-critical", stop(critical=("refusal-list/1",)), 70, FORM), ("refusal-list-without-root", stop(without(plan, "root")), 70, FORM))
    write("forms", "Records with placeholder signatures. Each refused one has one fault.", cases)


def slots():
    offered = lambda record, at, status="kept", code=None, known=None, **k: step("offered", {"status": status, "code": code, "known": known}, record=record, at=at, **k)
    asked = lambda at, *records, topic="/ops/cryo", **k: step("asked", {"items": [digest(r) for r in records], "with": len(records), "more": False, "covers": True}, question=find(full("topic", topic), **k), at=at)
    signed = lambda **k: find(issuer=B, audience=NODE, sign=True, **SIGNED, **k)
    old, new, low = listing(0), listing(1), listing(1, revision=str(NOON - 5))
    twin, third = listing(1, title="Another text"), listing(1, title="A third text")
    gone, back = listing(2, withdrawn=True), listing(3)
    by_id = lambda at, *records, who=A: step("asked", {"items": [digest(r) for r in records], "with": len(records), "more": False, "covers": True}, question=find(full("id", who)), at=at)
    late = lambda record, at, known: offered(record, at, "refused", "NOT_CURRENT", digest(known))
    stop = {"type": "wwap.revocation", "version": 1, "identity": NODE, "identity_sequence": "0", "delegation_ids": ["d1"], "effective_at": day(3), "reason": "stolen", **SIGNED}
    ten_days = {"type": "wwap.delegation", "version": 1, "delegation_id": "d1", "identity": B, "identity_sequence": "0", "key": base.key("mesh-work")["entry"], "purposes": ["offer"], "limits": [], "not_before": day(0), "expires_at": day(10), **SIGNED}
    thief, owner = node(2, at=[], region=None, withdrawn=True), node(3)
    start = {**base.first("mesh slots", 1, ["mesh-node"], base.commitment(1, "mesh-next")), **SIGNED}
    me = digest(start)
    base.PENDING.clear()
    grant = {"type": "wwap.delegation", "version": 1, "delegation_id": "d1", "identity": me, "identity_sequence": "0", "key": base.key("mesh-work")["entry"], "purposes": ["offer"], "limits": [], "not_before": day(0), "expires_at": day(60), **SIGNED}
    renewed = {**start, "sequence": "1", "identity": me, "previous": me, "keys": base.entries("mesh-next"), "next": None, "nonce": base.ident("mesh slots 1"), "issued_at": day(2)}
    mine = listing(issuer=me)
    agreed = [(book, {"type": "wwap.book-consent", "version": 1, "issuer": KEEPS, "book_record": book, "issued_at": day(0), **SIGNED}) for KEEPS in [name("keeper of the older ledger")] for book in (name("first new book"), name("second new book"))]
    cases = [
        story("higher-revision-replaces", [6], [offered(old, day(0)), offered(new, day(1)), asked(day(1), new), late(old, day(1), new)]),
        story("the-same-record-again", [6], [offered(old, day(0)), offered({**old, "signatures": SIGNED["signatures"] * 2}, day(1), "known")]),
        story("lower-revision-issued-later", [6], [offered(old, day(0)), late(low, day(1), old), asked(day(1), old)]),
        story("contradiction", [6], [offered(old, day(0)), offered(new, day(1)), late(twin, day(1), new), asked(day(1), new, twin), late(old, day(1), new), late(third, day(1), new), asked(day(1), new, twin), offered(back, day(3)), asked(day(3), back)], "Two records with one revision are both kept and returned. The next revision ends it"),
        story("record-without-a-slot-again", [6, 21], [offered(witness([A]), day(0)), offered(witness([A]), day(5), "known")]),
        story("other-slots", [6], [offered(old, day(0)), offered(listing(0, listing_id="valves"), day(0)), offered(listing(0, issuer=B), day(0)), asked(day(0), old, listing(0, listing_id="valves"), listing(0, issuer=B))]),
        story("slots-of-held", [6], [offered(held(), day(0)), offered(held(root=name("root 2")), day(0)), offered(held(kind="book", of=name("book")), day(0)), offered(held(1, kind="book", of=name("book"), root=name("root 3")), day(1)),
                                     step("asked", {"items": [digest(held(1, kind="book", of=name("book"), root=name("root 3")))], "with": 1, "more": False, "covers": True}, question=find(full("object", name("book"))), at=day(1)),
                                     step("asked", {"items": [digest(held())], "with": 1, "more": False, "covers": True}, question=find(full("object", name("root"))), at=day(1))]),
        story("withdrawal-and-a-new-beginning", [7], [offered(old, day(0)), offered(gone, day(2)), asked(day(2), gone), late(new, day(2), gone), offered(back, day(3)), asked(day(3), back)]),
        story("withdrawal-outlives-its-record", [7], [offered(gone, day(10)), late(new, day(20), gone), asked(day(91), gone), asked(day(92)), late(listing(9, revision=new["revision"]), day(95), gone), offered(listing(15, revision=new["revision"]), day(100))],
              "The record ended on day 92. The mark stays until 90 days after the first receipt, which is day 100"),
        story("expired", [7], [offered(old, day(89)), asked(day(89), old), asked(day(90)), offered(old, day(90), "refused", "NOT_CURRENT")]),
        story("not-yet-issued", [23], [offered(new, day(1, 11, 54, 59), "refused", "NOT_CURRENT"), offered(new, day(1, 11, 55))]),
        story("another-topic", [6, 35], [offered(old, day(0)), offered(listing(1, topics=["/ops/heat"]), day(1)), asked(day(1)), asked(day(1), listing(1, topics=["/ops/heat"]), topic="/ops/heat")]),
        story("stolen-key", [7], [offered(node(), day(0)), offered(thief, day(2), by="d1"), by_id(day(2), thief, who=NODE), offered(stop, day(3)), by_id(day(3), stop, who=NODE), offered(owner, day(3)), by_id(day(3), stop, owner, who=NODE)]),
        story("delegation-ended", [7], [offered(ten_days, day(0)), offered(listing(issuer=B), day(0), by="d1"), offered(notice(), day(0), by="d1"), by_id(day(9), ten_days, listing(issuer=B), notice(), who=B), by_id(day(11), notice(), who=B)],
              "The delegation ended on day 10. The listing has a slot and is returned no more, and the notice has none"),
        story("revocation-for-later", [7], [offered(listing(issuer=NODE), day(0), by="d1"), offered(stop, day(2)), asked(day(2), listing(issuer=NODE)), asked(day(3))]),
        story("revocation-was-dropped", [39], [offered(listing(issuer=NODE), day(0), by="d1"), offered(stop, day(3)), step("dropped", record=stop), offered(listing(4, issuer=NODE), day(4), "refused", "NOT_AUTHORIZED", by="d1"), asked(day(4)),
                                               offered(listing(4, issuer=NODE), day(4)), asked(day(4), listing(4, issuer=NODE))], "The last one is signed with the identity keys"),
        story("signed-again-after-the-delegation-ended", [7, 21], [offered(notice(issuer=NODE), day(0), by="d1"), offered(stop, day(3)), by_id(day(3), stop, who=NODE), offered(notice(issuer=NODE), day(4), by="d1", status="refused", code="NOT_AUTHORIZED"), offered(notice(issuer=NODE), day(4)), by_id(day(4), stop, notice(issuer=NODE), who=NODE)],
              "The same record with another valid signature is taken once the holder has stopped returning the first copy"),
        story("never-listed", [16, 15], [offered({"type": "wwap.receipt", "version": 1, **SIGNED}, day(0), "refused", "NOT_WANTED"), offered(card(), day(0), "refused", "NOT_WANTED"), offered(parcel(), day(0), "refused", "NOT_WANTED"),
                                         offered(held(count=1, state="delivered"), day(0), "refused", "NOT_WANTED")], "The last one shows who received something and when"),
        story("evidence-is-missing", [22, 23], [offered(listing(0, issuer=B), day(0), "refused", "EVIDENCE_MISSING"), offered(old, day(0)), asked(day(0), old), step("evidence-arrives", OK, signers=[B]), offered(listing(0, issuer=B), day(0))], "The node refuses only the records of the identity whose evidence it lacks", signers=[A]),
        story("dropped-and-offered-again", [21], [offered(old, day(0)), step("dropped", OK, record=old), asked(day(1)), offered(old, day(1)), asked(day(1), old)], "A dropped record is taken again like a new one. A lower revision is still refused, because the mark stays"),
        story("mark-stays-after-a-drop", [39], [offered(new, day(1)), step("dropped", OK, record=new), late(old, day(1), new)]),
        story("node-that-does-not-want-to-be-found", [8], [offered(node(listed=False), day(0), "refused", "NOT_WANTED")]),
        story("node-stops-being-listed", [8], [offered(node(), day(0)), offered(node(1, listed=False), day(1), "refused", "NOT_WANTED"), by_id(day(1), node(), who=NODE), offered(thief, day(2)), by_id(day(2), thief, who=NODE), offered(node(3, listed=False), day(3), "refused", "NOT_WANTED"), by_id(day(3), thief, who=NODE)],
              "The unlisted record alone leaves the old address in the mesh. The withdrawal takes it out of use"),
        story("newer-identity-record", [7], [offered(start, day(0)), offered(grant, day(0)), offered(mine, day(0), by="d1"), by_id(day(1), start, grant, mine, who=me), offered(renewed, day(2)), by_id(day(2), start, renewed, who=me)], "The delegation belongs to sequence 0 and ends with the next identity record"),
        story("time-and-nonce-of-a-question", [18], [offered(old, day(0)), step("asked", {"items": [digest(old)], "with": 1, "more": False, "covers": True}, question=find(issued_at=day(40)), at=day(0)), step("asked", LATE, question=signed(issued_at=day(40)), at=day(0)),
                                                    step("asked", {"items": [digest(old)], "with": 1, "more": False, "covers": True}, question=signed(issued_at=day(0)), at=day(0)), step("asked", LATE, question=signed(issued_at=day(0)), at=day(0, 12, 1))], "Only a signed question has a time and a nonce that count"),
        story("report-of-a-fast-clock", [14, 21], [offered(witness([name("a")], recorded_at=day(9)), day(0)), step("offered", {"status": "refused", "code": "NOT_CURRENT", "known": None}, record=notice(issued_at=day(9)), at=day(0))], "WIR-009 exempts recorded_at"),
        story("one-keeper-agrees-to-two-books", [44], [offered(yes, day(0), book=book) for book, yes in agreed] + [step("asked", {"items": [digest(yes)], "with": 1, "more": False, "covers": True}, question=find(full("object", book)), at=day(0)) for book, yes in agreed],
              "Both books carry over the same older ledger. The two consents prove the fault of its keeper (LDG-048), so the holder keeps and returns both"),
        story("bad-form", [21], [offered(listing(topics=["/wwap/directory"]), day(0), "refused", "MALFORMED"), offered(old, day(0))])]
    write("slots", "What a node with the region /0 answers to offered records and to questions. The signatures count as checked. The node has the evidence of every signer, or at first only of those in signers.", cases)


def about(record, whole=False):
    """What a report or a refusal is about: a record by its name, or a listing with all its revisions."""
    return {"issuer": record["issuer"], "listing_id": record["listing_id"]} if whole else {"object": digest(record)}


STOPS = {"issuer": D, "listing_id": "stop"}


class Tale:
    """The steps of the groups about refusals, with short names."""

    def __init__(self):
        self.steps = []

    def do(self, do, expect=OK, **given):
        self.steps.append(step(do, expect, **given))
        return self

    def offer(self, record, at, status="kept", code=None, known=None):
        return self.do("offered", {"status": status, "code": code, "known": known and digest(known)}, record=record, at=at)

    def unwanted(self, record, at):
        return self.offer(record, at, "refused", "NOT_WANTED")

    def ask(self, at, records, left=0, lists=(), key_=("topic", "/ops/cryo"), more=False, **k):
        said = {"left-out/1": {"count": str(left), "lists": list(lists)}} if left else {}
        return self.do("asked", {"items": [digest(r) for r in records], "with": len(records), "more": more, "covers": True, **said}, question=find(full(*key_), **k), at=at)


def refusals():
    pumps, later, last, valves, other = listing(0), listing(1), listing(2, withdrawn=True, title="withdrawn"), listing(0, listing_id="valves"), listing(0, issuer=B)
    file = name("film")
    parts = [name("film piece 0"), name("film piece 1")]
    copy_of = held(kind="file", of=file, count=2, size="300000")
    of_a = [listing(0), feed(), notice(issuer=A), node(issuer=A)]
    by_a = {"issuer": A, "listing_id": None}
    rule = {"extensions": {"filter/1": {"issuers": [B]}}, "critical_extensions": ["filter/1"], "types": ["wwap.listing"]}
    stopped = {"type": "wwap.revocation", "version": 1, "identity": A, "identity_sequence": "0", "delegation_ids": ["d1"], "effective_at": day(1), "reason": "stolen", **SIGNED}
    cases = [
        story("refused-listing-does-not-come-back", [66, 21, 19], Tale().offer(pumps, day(0)).do("refuse", about=about(pumps), at=day(1)).ask(day(1), [], 1).do("get-object", UNWANTED, name=digest(pumps), at=day(1)).unwanted(pumps, day(2)).ask(day(2), [], 1).steps,
              "Another node offers the record on the next day, as when it copies. The answer still covers the region and says that something is left out"),
        story("refused-name-covers-one-record", [66], Tale().offer(pumps, day(0)).do("refuse", about=about(pumps), at=day(0)).unwanted(pumps, day(1)).offer(later, day(1)).ask(day(1), [later]).steps, "The next revision has another name and takes the place of the refused one"),
        story("refused-listing-with-all-its-revisions", [66], Tale().offer(pumps, day(0)).offer(valves, day(0)).do("refuse", about=about(pumps, True), at=day(0)).unwanted(later, day(1)).ask(day(1), [valves], 1).steps, "The earlier revision no longer counts"),
        story("refused-before-it-arrives", [66], Tale().do("refuse", about=about(pumps, True), at=day(0)).ask(day(0), []).unwanted(pumps, day(0)).ask(day(0), [], 1).steps, "A node counts what it has met"),
        story("refused-issuer", [66], Tale().offer(of_a[0], day(0)).offer(of_a[1], day(0)).offer(of_a[3], day(0)).do("refuse", about=by_a, at=day(0)).unwanted(of_a[2], day(0)).unwanted(held(issuer=A), day(0)).ask(day(0), [of_a[3]], 3, key_=("id", A)).ask(day(0), [], 1, key_=("object", name("root")))
              .offer(node(1, issuer=A), day(1)).offer(other, day(1)).steps, "The node record of the issuer is still kept and returned, because others need it to reach the issuer"),
        story("refused-withdrawal-raises-the-mark", [66, 7], Tale().offer(pumps, day(0)).do("refuse", about=about(pumps, True), at=day(0)).unwanted(last, day(2)).ask(day(2), []).do("refusal-ends", about=about(pumps, True), at=day(3)).offer(later, day(3), "refused", "NOT_CURRENT", last).steps,
              "The withdrawn listing is not counted any more, and the earlier revisions stay out after the refusal has ended"),
        story("refusal-with-an-end", [66], Tale().offer(pumps, day(0)).do("refuse", about=about(pumps), at=day(0), until=day(5)).unwanted(pumps, day(4)).ask(day(5), []).offer(pumps, day(5)).ask(day(5), [pumps]).steps),
        story("operator-ends-the-refusal", [66], Tale().offer(pumps, day(0)).do("refuse", about=about(pumps), at=day(0)).do("refusal-ends", about=about(pumps), at=day(1)).ask(day(1), []).do("get-object", ABSENT, name=digest(pumps), at=day(1)).offer(pumps, day(1)).ask(day(1), [pumps]).steps,
              "The node has not kept the listing. It takes it again when somebody offers it"),
        story("what-is-left-out-is-counted-under-the-question", [66], Tale().offer(pumps, day(0)).offer(other, day(0)).do("refuse", about=about(pumps), at=day(0)).ask(day(0), [other], 1).ask(day(0), [], types=["wwap.feed"]).ask(day(0), [], key_=("topic", "/ops/heat")).ask(day(0), [], 1, key_=("id", A)).steps,
              "Another type and another key bring no count"),
        story("count-is-taken-before-limit-and-filter", [66], Tale().offer(pumps, day(0)).offer(valves, day(0)).offer(other, day(0)).offer(listing(0, issuer=C), day(0)).do("refuse", about=about(pumps), at=day(0)).do("refuse", about=about(valves), at=day(0)).ask(day(0), [other], 2, more=True, limit=1).ask(day(0), [other], 2, **rule).steps),
        story("refused-record-that-has-ended", [66], Tale().offer(listing(0, expires_at=day(3)), day(0)).do("refuse", about=about(pumps, True), at=day(0)).ask(day(2), [], 1).ask(day(3), []).steps),
        story("unverified-record-is-not-counted", [66, 23], Tale().do("refuse", about={"issuer": B, "listing_id": None}, at=day(0)).unwanted(other, day(0)).ask(day(0), []).steps, "The node lacks the evidence of B and does not look for it", signers=[A]),
        story("narrower-decision-counts", [66], Tale().do("refuse", about=by_a, at=day(0)).do("keep-by-choice", about=about(valves, True), at=day(0)).unwanted(pumps, day(0)).offer(valves, day(0)).ask(day(0), [valves], 1).do("refuse", about=about(valves), at=day(0)).ask(day(0), [], 2).steps),
        story("refused-file", [66, 21], Tale().do("agrees-to-keep", file=file, pieces=parts).do("offered-object", {"status": "kept", "code": None, "known": None}, name=parts[0], at=day(0)).offer(copy_of, day(0)).do("get-object", name=parts[0], at=day(0)).do("refuse", about={"object": file}, at=day(0))
              .do("get-object", UNWANTED, name=parts[0], at=day(0)).do("offered-object", {"status": "refused", "code": "NOT_WANTED", "known": None}, name=parts[1], at=day(0)).unwanted(held(1, issuer=OTHER, kind="file", of=file, count=2, size="300000"), day(1)).ask(day(1), [], 2, key_=("object", file)).steps),
        story("object-that-nobody-agreed-to-keep", [21], Tale().do("offered-object", {"status": "refused", "code": "NOT_WANTED", "known": None}, name=name("a stranger's film"), at=day(0)).do("get-object", ABSENT, name=name("a stranger's film"), at=day(0)).steps),
        story("refused-record-under-an-ended-delegation-raises-no-mark", [66, 7], Tale().do("refuse", about=about(pumps, True), at=day(0)).offer(stopped, day(1)).do("offered", {"status": "refused", "code": "NOT_WANTED", "known": None}, record=later, by="d1", at=day(1))
              .do("refusal-ends", about=about(pumps, True), at=day(2)).offer(pumps, day(2)).steps, "Whoever still has the key of the ended delegation cannot keep the listing out with a higher revision"),
        story("material-that-shows-abuse-of-a-child", [66], Tale().do("agrees-to-keep", file=file, pieces=parts).do("offered-object", {"status": "kept", "code": None, "known": None}, name=parts[0], at=day(0)).offer(copy_of, day(0)).do("refuse", about={"object": file}, at=day(0), reason="child-abuse")
              .do("get-object", ABSENT, name=parts[0], at=day(0)).do("offered-object", {"status": "refused", "code": "NOT_WANTED", "known": None}, name=parts[0], at=day(0)).unwanted(copy_of, day(0)).ask(day(0), [], key_=("object", file)).steps, "The node does not hold it, and says no more"),
        story("notices-by-strangers-remove-nothing", [63], Tale().offer(pumps, day(0)).offer(notice(issuer=B, subject=digest(pumps)), day(0)).offer(notice(issuer=C, subject=digest(pumps)), day(0)).offer(notice(issuer=D, subject=digest(pumps)), day(0)).ask(day(0), [pumps])
              .ask(day(0), [notice(issuer=x, subject=digest(pumps)) for x in (B, C, D)], key_=("object", digest(pumps))).steps)]
    cases.append(story("withdrawal-before-refusal", [66, 7],
                       Tale().offer(pumps, day(0)).offer(last, day(2))
                       .do("refuse", about=about(pumps, True), at=day(2)).ask(day(2), [])
                       .do("refusal-ends", about=about(pumps, True), at=day(3))
                       .offer(later, day(3), "refused", "NOT_CURRENT", last).steps,
                       "A withdrawal already held also leaves just the mark when the operator refuses the listing"))
    write("refusals", "What a node with the region /0 answers after its operator refused something. about names an object, a listing with all its revisions, or with listing_id null all that an issuer publishes. left-out/1 is the extension of the answer, and is missing when the answer has none. The signatures count as checked.", cases)


def reports():
    pumps, valves = listing(0), listing(0, listing_id="valves")
    file = name("film")
    parts = [name("film piece 0")]
    bill = lambda n, record=pumps, class_="fraud", what=None, **k: {"report_id": f"report-{n:020d}", "about": what or about(record, True), "class": class_, "reason": "The summary promises what does not exist", "reply_to": None, **k}
    said = lambda state, at, text=None: {"state": state, "at": at, "text": text}
    tell = lambda tale, state, at, n=1, since=None, text=None, group="192.0.0.0/16", **k: tale.do("reported", said(state, since or at, text), report=bill(n, **k), group=group, at=at)
    tales = []

    def tale(what, rules, *acts, note=None, room=256, acts_on=(), start=(pumps, valves)):
        told = Tale()
        for record in start:
            told.offer(record, day(0))
        for act in acts:
            act(told)
        tales.append(story(what, rules, told.steps, note, room=room, **({"acts_on": list(acts_on)} if acts_on else {})))
    r = lambda *a, **k: lambda told: tell(told, *a, **k)
    d = lambda *a, **k: lambda told: told.do(*a, **k)
    x = lambda method, *a, **k: lambda told: getattr(told, method)(*a, **k)
    decides = lambda refuse, at, record=pumps, what=None, **k: d("operator-decides", about=what or about(record, True), refuse=refuse, at=at, **k)
    tale("kept-after-a-decision", [67, 68], r("received", day(1)), r("received", day(2), since=day(1)), decides(False, day(3), text="The certificate exists"), r("kept", day(4), since=day(3), text="The certificate exists"), x("ask", day(4), [pumps, valves]), note="The same members sent again bring the decision")
    tale("refused-after-a-decision", [67, 68, 66], r("received", day(1)), decides(True, day(2)), r("refused", day(3), since=day(2)), x("unwanted", pumps, day(3)), x("ask", day(3), [valves], 1), r("refused", day(4), 2), note="The second report finds the refusal and is not stored")
    tale("not-held", [67], r("not-held", day(1), record=listing(0, issuer=C)), r("not-held", day(1), 2, what={"object": name("nothing")}))
    tale("same-identifier-with-other-members", [67], r("received", day(1)), d("reported", WRONG, report=bill(1, reason="Something else"), group="192.0.0.0/16", at=day(1)))
    tale("many-reports-change-nothing", [68], *(d("reported-many", {"received": 40}, report=bill(1), group=g, count=40, at=day(1)) for g in ("192.0.0.0/16", "198.51.0.0/16", "203.0.0.0/16")), x("ask", day(1), [pumps, valves]), note="120 reports, and the listing stays until a person decides")
    tale("one-network-fills-a-quarter", [68], d("reported-many", {"received": 2, "BUSY": 3}, report=bill(1), group="192.0.0.0/16", count=5, at=day(1)), r("received", day(1), 9, group="198.51.0.0/16"), room=8)
    tale("no-report-gives-way", [68], *(d("reported-many", {"received": 2}, report=bill(1), group=g, count=2, at=day(1)) for g in ("a", "b", "c", "d")), d("reported", BUSY, report=bill(9), group="e", at=day(2)), decides(False, day(3)), r("received", day(3), 9, group="e"), room=8,
         note="Four networks have filled the space. After the decision about the subject there is room again")
    tale("class-that-refuses-at-once", [68, 66], r("received", day(1), class_="malware"), x("unwanted", pumps, day(2)), x("ask", day(2), [valves], 1), x("offer", pumps, day(8)), r("received", day(8), class_="malware", since=day(1)), r("received", day(8), 2, class_="malware"), x("ask", day(8), [valves, pumps]), acts_on=["malware"],
         note="The operator chose this for the class. Without a decision it ends after 7 days, and a second report does not begin it again")
    tale("class-that-refuses-at-once-and-a-decision", [68], r("received", day(1), class_="malware"), decides(False, day(2)), x("offer", pumps, day(2)), r("kept", day(2), class_="malware", since=day(2)), acts_on=["malware"])
    tale("another-class-does-not", [68], r("received", day(1)), x("ask", day(1), [pumps, valves]), acts_on=["malware"])
    tale("objection", [68], d("refuse", about=about(pumps, True), at=day(1)), r("refused", day(2)), r("received", day(2), 2, class_="objection"), decides(False, day(3), text="We were wrong"), r("kept", day(3), 2, class_="objection", text="We were wrong"), x("offer", pumps, day(3)), x("ask", day(3), [valves, pumps]))
    tale("objection-without-a-refusal", [68], r("kept", day(2), class_="objection"))
    tale("objection-of-a-refused-issuer", [68, 66], d("refuse", about={"issuer": A, "listing_id": None}, at=day(1)), r("received", day(2), class_="objection"), decides(False, day(3)), x("offer", pumps, day(3)), x("unwanted", valves, day(3)), x("ask", day(3), [pumps], 1), note="The operator keeps this one listing and goes on refusing the others")
    tale("about-all-listings-of-an-issuer", [67], r("received", day(1), what={"issuer": A, "listing_id": None}), decides(True, day(1), what={"issuer": A, "listing_id": None}), x("ask", day(1), [], 2))
    tale("abuse-of-a-child", [66, 67], d("agrees-to-keep", file=file, pieces=parts), d("offered-object", {"status": "kept", "code": None, "known": None}, name=parts[0], at=day(1)), r("received", day(1), what={"object": file}, class_="child-abuse"), decides(True, day(1), what={"object": file}, reason="child-abuse"),
         r("refused", day(2), since=day(1), what={"object": file}, class_="child-abuse"), r("not-held", day(2), 2, what={"object": file}, class_="child-abuse"), d("get-object", ABSENT, name=parts[0], at=day(2)), start=(), note="Whoever sent the report learns the decision. Nobody else can test the name")
    tale("result-is-kept-for-30-days", [67], r("received", day(1)), decides(False, day(2)), r("kept", day(31, 23), since=day(2)), r("received", day(32)))
    asks = lambda who, at, n: d("asked", {"items": [], "with": 0, "more": False, "covers": False}, question={**find(issuer=who, audience=NODE, nonce=f"report-{n:020d}", issued_at=at, **SIGNED), "region": None}, at=at)
    shows_abuse = d("refuse", about=about(pumps, True), at=day(1), reason="child-abuse"), x("unwanted", pumps, day(2))
    tale("issuer-objects-to-the-charge-of-abuse", [66, 68], *shows_abuse, r("not-held", day(2), class_="objection"), asks(A, day(2), 2), r("received", day(2, 12, 5), 2, class_="objection"), x("ask", day(2), [valves]), decides(False, day(3), text="We were wrong"),
         r("kept", day(3), 2, class_="objection", text="We were wrong"), x("offer", pumps, day(3)), x("ask", day(3), [valves, pumps]), note="After the first answer the issuer shows with a signed question who it is, and the operator sees the objection")
    tale("somebody-else-objects-to-the-charge-of-abuse", [66, 68], *shows_abuse, asks(B, day(2), 1), r("not-held", day(2), class_="objection"), asks(A, day(2), 2), r("not-held", day(2), 2), note="Another identity learns nothing, and neither does a report of another class with the question of the issuer")
    tale("issuer-objects-too-late-after-its-question", [68], *shows_abuse, asks(A, day(2), 1), r("not-held", day(2, 12, 5, 1), class_="objection"))
    tale("objection-with-the-object", [66, 68], *shows_abuse, asks(A, day(2), 1), d("reported", FORM, report=bill(1, class_="objection", object=b64(canonical(pumps))), group="192.0.0.0/16", at=day(2)), r("received", day(2), class_="objection"), d("get-object", ABSENT, name=digest(pumps), at=day(2)),
         note="The body with the object is refused and leaves nothing behind")
    answers = {"n1": "NOT_WANTED", "n2": None, "n3": "NOT_WANTED", "n4": "BUSY"}
    tales.append(case("an-objection-goes-to-those-that-refused", [68], {"sends_to": ["n1", "n3"]}, "Neither of them returned the item", **{"class": "objection"}, returned=["n2"], answers=answers))
    tales.append(case("a-report-goes-to-those-that-returned-the-item", [67], {"sends_to": ["n2", "n5"]}, **{"class": "fraud"}, returned=["n2", "n5"], answers={}))
    write("reports", "What a node answers to reports. room is the number of undecided reports that it stores, here often smaller than the 256 of the text. acts_on has the classes for which its operator chose a refusal before the decision. at in an answer is the instant of the decision, or before one that of the receipt. sends_to has the nodes to which a program sends a report: returned are those that returned the item, and answers has the codes that nodes gave when the issuer offered it with put, null for none.", tales)


def refusal_file(*entries):
    return "".join(sorted(canonical(e).decode() + "\n" for e in entries))


def stop_list(text="", n=0, **k):
    """The listing for a refusal list. The digest and root of the file are computed here."""
    data = text.encode() if isinstance(text, str) else text
    parts = [raw_digest(data[i:i + 262144]) for i in range(0, len(data), 262144)]
    value = {"name": raw_digest(data), "root": tree(parts)[0], "count": str(len(parts)), "size": str(len(data))} if data else None
    return listing(n, **{**STOPS, "kind": "module", "topics": ["/lists/refusals"], "title": "Listings with malware", "summary": "Programs that we ran and that did harm. An entry ends after 90 days. We look at each objection within a week",
                         "extensions": {"refusal-list/1": value, "contact/1": ["mailto:objections@example.org"]}, **k})


def entry(what, until=day(60), class_="malware"):
    return {"about": what, "class": class_, "until": until}


def refusal_lists():
    one, two, three = entry(about(listing(0))), entry({"issuer": B, "listing_id": None}, class_="spam"), entry(about(listing(0, issuer=C), True), class_="urn:example:out-of-date")
    good = refusal_file(one, two, three)
    lines = good.splitlines(True)
    cases = []
    f = lambda what, expect, text, listing_=None, rules=(70,), note=None: cases.append(case(what, rules, expect, note, listing=listing_ or stop_list(text), file=text))
    f("three-entries", {"entries": 3}, good)
    f("empty", {"entries": 0}, "")
    f("another-file", WRONG, good, stop_list(refusal_file(one)))
    f("empty-list-with-a-file", WRONG, good, stop_list())
    f("listing-without-a-list", FORM, good, listing(0))
    f("order", FORM, lines[1] + lines[0] + lines[2])
    f("line-twice", FORM, lines[0] * 2)
    f("no-line-feed-at-the-end", FORM, good[:-1])
    f("carriage-return", FORM, lines[0][:-1] + "\r\n")
    f("empty-line", FORM, "\n" + good)
    f("not-canonical", FORM, lines[0].replace(":", ": ", 1))
    f("another-member", FORM, refusal_file({**one, "note": "x"}))
    f("without-an-end", FORM, refusal_file(without(one, "until")))
    f("about-nothing", FORM, refusal_file(entry({"issuer": B})))
    f("longest-entry", {"entries": 1}, refusal_file(entry(about(listing(0)), LONGEST)))
    f("entry-is-too-long", FORM, refusal_file(entry(about(listing(0)), LONGEST[:-2] + "1Z")))
    for word in ("child-abuse", "intimate-image", "objection", "private-data"):
        f("class-" + word, FORM, refusal_file(one, entry({"object": name("film")}, class_=word)), rules=(70, 69))
    cases.append(case("handed-over-in-confidence", [70], {"entries": 2}, "Without a listing every class can stand in the file", listing=None, file=refusal_file(one, entry({"object": name("film")}, class_="child-abuse"))))
    write("refusal-lists", "A listing with refusal-list/1 and the text of its file. entries is their number. listing is null for a file that somebody handed over in confidence.", cases)


LONGEST = "2028-01-26T12:00:00Z"  # 400 days after 22 December 2026


def followed_lists():
    pumps, other, third = listing(0), listing(0, issuer=B), listing(0, issuer=C)
    revision = lambda n, *entries: {"listing": stop_list(refusal_file(*entries), n), "entries": list(entries)}
    result = lambda count, asks=False: {"would_refuse": count, "asks_the_operator": asks}
    second = {"issuer": sorted([D, OTHER])[0], "listing_id": "stop"}, {"issuer": sorted([D, OTHER])[1], "listing_id": "stop"}
    begin = lambda: Tale().offer(pumps, day(0)).offer(other, day(0)).offer(third, day(0))
    chosen = lambda tale, count, at, *entries, **k: tale.do("new-revision", result(count), **revision(0, *entries), at=at, agreed=True, **k)
    a, b = entry(about(pumps)), entry({"issuer": B, "listing_id": None}, class_="spam")
    leave = lambda tale, at, issuer=D: tale.do("leave-list", issuer=issuer, listing_id="stop", at=at)
    cases = [
        story("chosen-list", [70, 66], chosen(begin(), 2, day(0), a, b).ask(day(0), [third], 2, [STOPS]).unwanted(pumps, day(1)).do("get-object", UNWANTED, name=digest(pumps), at=day(1)).unwanted(listing(1, issuer=B), day(1)).steps, "The answer names the list because of which something is left out"),
        story("leaving-the-list", [70], leave(chosen(begin().do("refuse", about=about(other), at=day(0)), 1, day(0), a, b), day(1)).ask(day(1), [third], 1).offer(pumps, day(1)).unwanted(other, day(1)).ask(day(1), [third, pumps], 1).steps, "What the operator refused itself stays out"),
        story("entry-has-ended", [70], chosen(begin(), 1, day(0), entry(about(pumps), day(5))).unwanted(pumps, day(4)).offer(pumps, day(5)).steps),
        story("listing-of-the-list-has-ended", [70], begin().do("new-revision", result(1), listing=stop_list(refusal_file(a), expires_at=day(10)), entries=[a], at=day(0), agreed=True).unwanted(pumps, day(9)).offer(pumps, day(10)).steps, "A list that nobody renews loses its effect by itself"),
        story("list-is-withdrawn", [70], chosen(begin(), 1, day(0), a).do("new-revision", result(0), listing=stop_list("", 2, withdrawn=True), entries=[], at=day(2)).offer(pumps, day(2)).steps),
        story("withdrawal-without-a-file", [6, 70],
              chosen(begin(), 1, day(0), a)
              .do("new-revision", result(0), listing=listing(2, **STOPS, kind="module", withdrawn=True), entries=[], at=day(2))
              .do("new-revision", LATE, **revision(0, a), at=day(3))
              .offer(pumps, day(3)).steps,
              "A withdrawal without a file stops the list. Its previous revision cannot bring the entries back"),
        story("entry-is-taken-off-the-list", [70], chosen(begin(), 2, day(0), a, b).do("new-revision", result(0), **revision(1, b), at=day(1)).offer(pumps, day(1)).unwanted(other, day(1)).steps),
        story("operator-keeps-what-a-list-refuses", [70], chosen(begin().do("keep-by-choice", about=about(pumps), at=day(0)), 1, day(0), a, b).ask(day(0), [pumps, third], 1, [STOPS]).steps),
        story("wide-decision-of-the-operator-comes-before-a-narrow-entry", [70], chosen(begin().do("keep-by-choice", about={"issuer": A, "listing_id": None}, at=day(0)), 0, day(0), a).ask(day(0), [pumps, other, third]).steps),
        story("only-some-classes", [70], chosen(begin(), 1, day(0), a, b, classes=["malware"]).ask(day(0), [other, third], 1, [STOPS]).steps),
        story("two-lists", [70, 66], leave(chosen(begin(), 1, day(0), a).do("new-revision", result(1), listing=stop_list(refusal_file(b), issuer=OTHER), entries=[b], at=day(0), agreed=True).ask(day(0), [third], 2, second), day(1)).offer(pumps, day(1)).unwanted(other, day(1)).steps),
        story("list-that-would-empty-the-node", [70], chosen(Tale().do("offered-many", record=third, count=30, at=day(0)).offer(other, day(0)), 1, day(0), b).do("new-revision", result(30, True), **revision(1, b, entry({"issuer": C, "listing_id": None})), at=day(1))
              .do("get-object", name=digest({**third, "listing_id": "offer-0"}), at=day(1)).unwanted(other, day(1)).steps, "The node goes on with the entries of the revision before and asks its operator"),
        story("sixteen-records", [70], chosen(Tale().do("offered-many", record=third, count=16, at=day(0)), 0, day(0), b).do("new-revision", result(16), **revision(1, entry({"issuer": C, "listing_id": None})), at=day(1)).steps),
        story("one-in-twenty", [70], chosen(Tale().do("offered-many", record=third, count=17, at=day(0)).do("offered-many", record=pumps, count=323, at=day(0)), 0, day(0), b).do("new-revision", result(17), **revision(1, entry({"issuer": C, "listing_id": None})), at=day(1)).steps, "17 of 340"),
        story("more-than-one-in-twenty", [70], chosen(Tale().do("offered-many", record=third, count=17, at=day(0)).do("offered-many", record=pumps, count=322, at=day(0)), 0, day(0), b).do("new-revision", result(17, True), **revision(1, entry({"issuer": C, "listing_id": None})), at=day(1)).steps, "17 of 339")]
    cases.extend([
        story("preview-before-choosing", [70],
              begin().do("new-revision", result(1, True), **revision(0, a), at=day(0))
              .ask(day(0), [pumps, other, third]).steps,
              "Showing the impact of a list does not make the node follow it"),
        story("classes-follow-the-list", [70],
              chosen(begin(), 0, day(0), b, classes=["malware"])
              .do("new-revision", result(1), **revision(1, a, b), at=day(1))
              .ask(day(1), [other, third], 1, [STOPS]).steps,
              "The next revision does not add spam to the classes that the operator chose"),
    ])
    write("followed-lists", "What a node with the region /0 does with revisions of refusal lists. A list that the operator has just chosen has agreed true. would_refuse is the number of records held that the entries refuse. left-out/1 names the lists.", cases)


# 5.6 Advisories
def advisories():
    lattice, hashes = both = ["ml-dsa-65", "slh-dsa-shake-128s"]
    directory, publication = "wwap:directory/1", "wwap:publication/1"
    base_profiles = ("wwap:caller/1", "wwap:mesh-node/1", "wwap:mesh-reader/1", "wwap:provider/1", "wwap:verify/1")

    def says(issuer, target, name_, effect, n=0, more={}, critical=(), **k):
        value = {"target": target, "name": name_, "effect": effect, **more}
        value = {k: v for k, v in value.items() if v is not None}
        return notice(issuer, **{"subject": raw_digest(canonical(value)), "reason": "Fault", "issued_at": day(n), "extensions": {"advisory/1": value}, **({"critical_extensions": list(critical)} if critical else {}), **k})
    f = lambda what, fits, *a, **k: case(what, [71], {"fits": fits}, notice=says(A, *a, **k))
    allowed = {("document", "warn"): raw_digest(b"mesh vector file"), ("rule", "warn"): "WIR-034", ("program", "warn"): "pump-2.1", ("profile", "warn"): directory, ("profile", "stop-feature"): "wwap:mailbox/1", ("suite", "warn"): lattice, ("suite", "retire-suite"): hashes}
    targets, effects_ = ("document", "rule", "program", "profile", "suite"), ("warn", "stop-feature", "retire-suite")
    cases = [f(f"{target}-{effect}", (target, effect) in allowed, target, allowed.get((target, effect), "x"), effect) for target in targets for effect in effects_]
    pump = "program", "pump-2.1", "warn"
    cases += [f("unknown-target", False, "font", "x", "warn"), f("unknown-effect", False, "program", "x", "hold"), *(f(f"name-of-{n}-character" + "s" * (n != 1), 1 <= n <= 200, "program", "p" * n, "warn") for n in (0, 1, 200, 201)),
              f("name-that-is-no-digest", True, "document", "the file of last week", "warn"), f("name-that-is-no-requirement", True, "rule", "WIR", "warn"),
              f("wrong-subject", False, *pump, subject=name("other subject")), f("missing-member", False, *pump[:2], None), f("extra-member", False, *pump, more={"note": "x"}), f("wrong-kind", False, *pump, kind="confirmed"),
              case("listed-as-critical", [71], FORM, notice=says(A, *pump, critical=["advisory/1"])), case("not-a-notice", [71], {"fits": False}, notice={**says(A, *pump), "type": "wwap.listing"})]
    stop = lambda issuer, n=0, profile=directory, **k: says(issuer, "profile", profile, "stop-feature", n, **k)
    retire = lambda issuer, n=0, suite=hashes, **k: says(issuer, "suite", suite, "retire-suite", n, **k)
    warn = lambda issuer, n=0, suite=hashes, **k: says(issuer, "suite", suite, "warn", n, **k)
    row = lambda record: {"issuer": record["issuer"], **record["extensions"]["advisory/1"]}
    begun = lambda record, since: {**record["extensions"]["advisory/1"], "since": day(since) if type(since) is int else since}
    nothing = lambda *records: {"about": "no-effect", **records[0]["extensions"]["advisory/1"], "issuers": sorted(r["issuer"] for r in records)}
    follow = lambda *issuers: [step("follow", issuer=issuer, feed="works", at=day(0)) for issuer in issuers]
    comes = lambda record, n, expect=OK, feed="works", **k: step("advisory-arrives", expect, notice=record, at=day(n), **({"feed": feed} if feed else {}), **k)

    def sees(n, effects, shown, kept=None, suites=both, told=()):
        """effects has pairs of an advisory and the day since when its effect holds. kept is what counts, if it is not all that was shown."""
        rows = sorted(map(row, shown if kept is None else kept), key=lambda x: (x["issuer"], x["target"], x["name"]))
        return step("state", {"effects": sorted((begun(*pair) for pair in effects), key=lambda x: (x["target"], x["name"], x["effect"])), "suites": list(suites),
                              "shown": [{**row(r), "reason": r["reason"], "issued_at": r["issued_at"]} for r in shown], "kept": rows, "told": list(told)}, at=day(n))
    s = lambda what, steps, note=None, **k: cases.append(story(what, [71], steps, note, **k))
    a, b, c, d = stop(A), stop(B), stop(C), stop(D)
    s("follows-nobody", [comes(b, 1), sees(1, [], [])], "Software follows nobody until the operator chooses")
    s("stranger-has-no-effect", [*follow(A), comes(b, 1), sees(1, [], [])], "What anybody else signs stays an ordinary dispute")
    s("one-followed-issuer-is-enough", [*follow(A), comes(a, 1), sees(1, [(a, 1)], [a])], "The effect begins when the advisory arrives here")
    s("one-of-three-is-not-enough", [*follow(A, B, C), comes(a, 1), sees(1, [], [a]), comes(b, 1), sees(1, [(a, 1)], [a, b])], "Without another choice 2 must ask when the operator follows more than one")
    ra, rb, wc = retire(A), retire(B), warn(C)
    s("warn-of-another-issuer", [*follow(A, B, C), comes(ra, 1), comes(rb, 1), comes(wc, 1), sees(1, [(ra, 1)], [ra, rb, wc], suites=[lattice])], "It does not prevent what the two others ask for")
    old, early, later, last = warn(A, 0, lattice), warn(A, 1, lattice), retire(A, 2, lattice), warn(A, 3, lattice)
    s("later-word-replaces", [*follow(A), comes(early, 1), sees(1, [(early, 1)], [early]), comes(later, 2), sees(2, [(later, 2)], [early, later], [later], [hashes]), comes(last, 3), sees(3, [(last, 3)], [early, later, last], [last]),
                              comes(old, 4), sees(4, [(last, 3)], [early, later, last, old], [last])], "In both directions. An older one that arrives later replaces nothing")
    first, one, other = warn(A, 1), retire(A, 2), warn(A, 2, reason="The other word")
    s("same-instant", [*follow(A), comes(first, 1), sees(1, [(first, 1)], [first]), comes(one, 2), comes(other, 2), sees(2, [], [first, one, other], [])], "Two different ones with the same instant ask for nothing, and the earlier one no longer counts either")
    s("the-same-advisory-twice", [*follow(A), comes(a, 1), comes(a, 2, brought_by=C), sees(2, [(a, 1)], [a, a], [a])], "Another copy is no other word")
    again = stop(A, 5)
    end = lambda n, effective: step("delegation-ends", issuer=A, delegation="d1", effective_at=day(effective), at=day(n))
    s("revoked-delegation", [*follow(A), comes(a, 0, by="d1"), sees(0, [(a, 0)], [a]), sees(2, [(a, 0)], [a]), end(3, 1), sees(3, [], [a], []), comes(stop(A, reason="Still the old key"), 4, NOT_YOU, by="d1"), sees(4, [], [a], []), comes(again, 5), sees(5, [(again, 5)], [a, again], [again])],
      "The revocation takes effect when the software holds it, which is later than effective_at. An old advisory under this delegation that arrives afterwards is refused (WIR-023). Signed again with an identity key it counts")
    s("delegation-ends-later", [*follow(A), comes(a, 1, by="d1"), end(2, 4), sees(3, [(a, 1)], [a]), sees(4, [], [a], [])], "effective_at is later than the instant when the software first held it")
    newer, tie = stop(A, 1), stop(A, reason="Different reason")
    s("a-replaced-advisory-stays-replaced",
      [*follow(A), comes(a, 0), comes(newer, 1, by="d1"), end(2, 2), sees(2, [], [a, newer], []),
       comes(a, 3), sees(3, [], [a, newer, a], []), comes(again, 5), sees(5, [(again, 5)], [a, newer, a, again], [again])],
      "Ending the later notice's delegation does not bring back the earlier notice, even on replay")
    s("a-tie-needs-a-later-notice",
      [*follow(A), comes(a, 0), comes(tie, 1, by="d1"), end(2, 2), sees(2, [], [a, tie], []),
       comes(a, 3), sees(3, [], [a, tie, a], []), comes(again, 5), sees(5, [(again, 5)], [a, tie, a, again], [again])],
      "Two different notices at one instant. Ending one delegation does not break the tie")
    s("change-the-chosen-feed",
      [*follow(A), comes(a, 0), step("follow", issuer=A, feed="updates", at=day(1)), sees(1, [], [a], []),
       comes(a, 2), sees(2, [], [a, a], []), comes(a, 3, feed="updates"), sees(3, [(a, 3)], [a, a, a], [a])],
      "Only a copy proved in the feed now chosen by the operator counts")
    ahead = stop(A, 9)
    s("issued-too-far-ahead", [*follow(A), comes(a, 1), comes(ahead, 2, LATE), sees(2, [(a, 1)], [a])], "WIR-009 refuses it, so nobody can stand before every later word")
    future = stop(A, applies_from=day(5))
    s("applies-from-in-the-future", [*follow(A), comes(future, 1), sees(1, [], [future]), sees(4, [], [future]), sees(5, [(future, 5)], [future])], "The advisory counts at once. The effect waits")
    soon, far = stop(A, 1, applies_from=day(4)), stop(B, 2, applies_from=day(6))
    s("latest-applies-from", [*follow(A, B), comes(soon, 1), comes(far, 2), sees(2, [], [soon, far]), sees(4, [], [soon, far]), sees(6, [(soon, 6)], [soon, far])], "Two ask, and the effect waits for the later instant")
    behind = stop(C, 2, applies_from=day(9))
    s("later-applies-from-does-not-interrupt", [*follow(A, B, C), comes(a, 1), comes(b, 1), comes(behind, 2), sees(2, [(a, 1)], [a, b, behind])], "An effect that has begun ends only when no longer enough issuers ask for it")
    distant, postponed = stop(C, 1, applies_from=day(100)), stop(A, 2, applies_from=day(5))
    s("a-date-far-ahead-delays-nobody", [*follow(A, B, C), comes(distant, 1), comes(a, 2), sees(2, [], [distant, a]), comes(b, 3), sees(3, [(a, 3)], [distant, a, b])], "C asks only from its date on. A and B ask at once, and two are enough")
    s("the-issuer-names-a-later-date", [*follow(A), comes(a, 1), sees(1, [(a, 1)], [a]), comes(postponed, 2), sees(2, [], [a, postponed], [postponed]), sees(5, [(postponed, 5)], [a, postponed], [postponed])], "Its latest word asks for nothing before day 5")
    past = stop(A, 1, applies_from=day(1))
    s("applies-from-in-the-past", [*follow(A), comes(past, 3), sees(3, [(past, 3)], [past])], "The effect does not begin before enough issuers ask for it here")
    only = retire(A, 1, lattice)
    s("last-accepted-suite", [*follow(A), comes(only, 1), sees(1, [], [only], suites=[lattice], told=[nothing(only)])], "Without this suite the software could check nothing any more", suites=[lattice])
    two = retire(A, 1)
    s("two-suites-at-once", [*follow(A), comes(only, 1), comes(two, 1), sees(1, [], [only, two], told=[nothing(only), nothing(two)])], "Both retirements begin at one instant and would leave no suite")
    second = retire(A, 2)
    s("second-suite-later", [*follow(A), comes(only, 1), comes(second, 2), sees(2, [(only, 1)], [only, second], suites=[hashes], told=[nothing(second)])], "The first suite stays retired. The second is then the last one")
    again_ = warn(A, 3, lattice)
    s("the-reason-against-a-retirement-ends", [*follow(A), comes(only, 1), comes(second, 2), sees(2, [(only, 1)], [only, second], suites=[hashes], told=[nothing(second)]), comes(again_, 3), sees(3, [(second, 3), (again_, 3)], [only, second, again_], [second, again_], [lattice])],
      "The first suite is accepted again on day 3, and the second one is retired from then on and not from day 2")
    unknown = retire(A, 1, "no-such-suite")
    s("a-suite-that-the-software-does-not-have", [*follow(A), comes(unknown, 1), sees(1, [(unknown, 1)], [unknown])], "It is in force and changes nothing")
    s("the-operator-decides-later", [*follow(A), comes(two, 1), sees(1, [(two, 1)], [two], suites=[lattice]), step("keep", target="suite", name=hashes, at=day(2)), sees(2, [], [two])])
    stops = [stop(A, 1, profile) for profile in base_profiles]
    s("five-base-profiles", [*follow(A), *(comes(r, 1) for r in stops), sees(1, [], stops, told=[nothing(r) for r in stops])], "The operator is told who asked")
    asked = [r for issuer in (A, B) for r in (stop(issuer, 1), stop(issuer, 1, publication), retire(issuer, 1, lattice), retire(issuer, 1))]
    s("decision-of-the-operator", [*follow(A, B), step("keep", target="suite", name=lattice, at=day(0)), step("keep", target="profile", name=publication, at=day(0)), *(comes(r, 1) for r in asked), sees(1, [(asked[0], 1), (asked[3], 1)], asked, suites=[lattice])],
      "The operator keeps one suite and one profile. The two others change")
    s("issuer-no-longer-followed", [*follow(A, B, C), comes(a, 1), comes(b, 1), sees(1, [(a, 1)], [a, b]), step("leave", issuer=A, at=day(2)), sees(2, [], [a, b], [b])], "One ask is left, and the operator still follows two")
    s("one-issuer-remains", [*follow(A, B), comes(a, 1), comes(b, 1), sees(1, [(a, 1)], [a, b]), step("leave", issuer=B, at=day(2)), sees(2, [(a, 1)], [a, b], [a])], "The operator follows one issuer, and one ask is enough")
    gone, back = retire(A, 1), warn(A, 2)
    s("suite-accepted-again", [*follow(A), comes(gone, 1), sees(1, [(gone, 1)], [gone], suites=[lattice]), comes(back, 2), sees(2, [(back, 2)], [gone, back], [back])])
    s("copy-from-a-stranger", [*follow(A), comes(a, 1, feed=None, brought_by=C), sees(1, [], [a], []), comes(a, 2, brought_by=C), sees(2, [(a, 2)], [a, a], [a])], "It is shown at once, and counts as soon as the software has found it in the feed that the operator chose")
    s("another-feed", [*follow(A), comes(a, 1, feed="alerts"), sees(1, [], [a], [])], "The operator follows A in the feed works. What stands in another feed of A is shown and does not count")
    s("operator-asks-for-three", [*follow(A, B, C), step("choose", number=3, at=day(0)), comes(a, 1), comes(b, 1), sees(1, [], [a, b]), comes(c, 2), sees(2, [(a, 2)], [a, b, c])])
    s("operator-asks-for-one", [*follow(A, B, C), step("choose", number=1, at=day(0)), comes(a, 1), sees(1, [(a, 1)], [a])])
    held_ = [says(issuer, "program", "pump-2.1", "warn") for issuer in (B, A)]
    s("limit-of-1024", [*follow(A, B), comes(held_[0], 0), comes(held_[1], 0), comes(stop(A, 1, publication), 1), step("many-arrive", notice=says(A, "program", "w0000", "warn"), count=1024, at=day(2), feed="works"),
                        step("kept-of", {"kept": 1024, "of_these": ["pump-2.1", "w0001", "w1023"], "effects": [begun(held_[1], 0)], "told": [{"about": "limit", "issuer": A, "dropped": 2}]}, issuer=A, names=["pump-2.1", publication, "w0000", "w0001", "w1023"], at=day(3))],
      "1,026 of A count. The oldest one has an effect, because B asks for the same, and stays. The two oldest of the others leave")
    write("advisories", "Advisories. fits is false when the extension has no effect and the notice is an ordinary dispute. The other cases show the software of one operator, which follows nobody until a step says so and accepts the suites in suites, or without them ml-dsa-65 and slh-dsa-shake-128s. since is the beginning of an effect. brought_by has who brought a copy.", cases)


# 6 Find, get and put
def finds():
    records = {"pumps": listing(0), "valves": listing(0, listing_id="valves", topics=["/ops/cryo/valves"]), "warm": listing(0, issuer=B, topics=["/ops/heat"]), "cheap": listing(0, issuer=C, price={**listing()["price"], "amount": "80"}),
               "free-text": listing(0, issuer=D, title="Pumpen", languages=["de"]), "role": node(roles=["directory"]), "statement": witness([name("answer")])}
    everything = list(records)
    size = lambda *names_: sum(len(canonical(records[n])) for n in names_)
    row = lambda n: {"name": digest(records[n]), "type": records[n]["type"], "size": str(size(n))}
    cases, wide = [], {"own": "/0"}

    def f(what, question, listed, sent=None, more=False, covers=True, setup=None, rules=(17, 18, 19), **k):
        expect = {"items": [row(n) for n in listed], "with": [digest(records[n]) for n in (listed if sent is None else sent)], "next": part(question), "more": more, "region": (setup or wide)["own"], "covers": covers}
        cases.append(case(what, rules, expect, node=setup or wide, received=k.pop("received", everything), question=question, at=day(1), **k))
    assert size("cheap") < size("valves")  # it would still fit where the longer one before it does not
    f("one-key", find(), ["pumps", "valves", "cheap", "free-text"])
    f("in-the-order-of-arrival", find(), ["free-text", "cheap", "pumps"], received=["free-text", "warm", "cheap", "pumps"])
    f("everything", find("/0"), everything)
    f("nothing-there", find(full("topic", "/ops/cry")), [])
    f("one-type", find("/0", types=["wwap.witness"]), ["statement"])
    f("two-types", find("/0", types=["wwap.node", "wwap.witness"]), ["role", "statement"])
    f("types-without-a-match", find(types=["wwap.feed"]), [])
    f("limit", find(limit=2), ["pumps", "valves"], more=True)
    f("limit-is-exactly-enough", find(limit=4), ["pumps", "valves", "cheap", "free-text"])
    f("no-bodies", find(bytes=0), ["pumps", "valves", "cheap", "free-text"], [])
    f("bodies-up-to-the-limit", find(bytes=size("pumps", "valves")), ["pumps", "valves", "cheap", "free-text"], ["pumps", "valves"])
    f("the-first-that-does-not-fit-ends-it", find(bytes=size("pumps", "valves") - 1), ["pumps", "valves", "cheap", "free-text"], ["pumps"])
    f("evidence-counts-once-for-each-signer", find(bytes=size("pumps", "valves", "cheap") + 2000), ["pumps", "valves", "cheap", "free-text"], ["pumps", "valves", "cheap"], setup={**wide, "evidence": {A: 1000, C: 1000, D: 1000}})
    f("evidence-does-not-fit", find(bytes=size("pumps", "valves", "cheap") + 1999), ["pumps", "valves", "cheap", "free-text"], ["pumps", "valves"], setup={**wide, "evidence": {A: 1000, C: 1000, D: 1000}})
    for label, who, signed, sent in (("signed-own", A, True, ["pumps"]), ("unsigned-own", A, False, []),
                                     ("signed-other", NODE, True, [])):
        f(label + "-evidence", find(sign=signed, bytes=size("pumps")), ["pumps"], sent,
          setup={**wide, "id": who, "evidence": {A: 1000}}, received=["pumps"], rules=(18, 22))
    f("no-region", {**find(), "region": None}, [], covers=False)
    own = lambda text, **k: {"own": text, **k}  # the key of /ops/cryo begins with 0a, 0000 1010
    f("own-region-contains-the-key", find(), ["pumps"], setup=own("08/5"), received=["pumps"])
    f("own-region-is-elsewhere", find(), ["pumps"], covers=False, setup=own("68/5"), received=["pumps"])
    assert key("id", NODE)[0] not in "67"  # outside 68/5
    f("own-record-outside-the-own-region", find(full("id", NODE)), ["role"], covers=False, setup=own("68/5"), received=["role"], rules=(17,))
    f("listings-elsewhere-without-the-role-directory", find(types=["wwap.listing"]), ["pumps"], covers=False, setup=own("68/5"), received=["pumps"], rules=(19, 41))
    f("node-without-a-region", find(), ["pumps"], covers=False, setup=own(None), received=["pumps"], rules=(19,))
    f("question-is-wider-than-the-own-region", find("0/4"), ["pumps"], covers=False, setup=own("08/5"), received=["pumps"], rules=(19,))
    f("part-that-is-not-complete", find(), ["pumps"], covers=False, setup=own("08/5", held_back=["0a/8"]), received=["pumps"], rules=(19, 37))
    f("another-part-is-not-complete", find(), ["pumps"], setup=own("08/5", held_back=["0b/8"]), received=["pumps"], rules=(19, 37))
    f("directory-covers-listings", find(types=["wwap.listing"]), ["pumps"], setup=own("68/5", directory=True), received=["pumps"], rules=(41,))
    f("directory-does-not-cover-the-rest", find(), ["pumps"], covers=False, setup=own("68/5", directory=True), received=["pumps"], rules=(41,))
    records["policy"] = listing(issuer=NODE, listing_id="policy", topics=["/lab/policy"], title="Directory policy",
                                summary="No discretionary refusals. No refusal lists.", price=None)
    directory = {"setup": own(None, directory=True, id=NODE), "received": ["role", "policy", "pumps"]}
    by_id = full("id", NODE)
    f("directory-policy-by-issuer", find(by_id, types=["wwap.listing"]), ["policy"], rules=(2, 19, 41), **directory)
    f("directory-ordinary-issuer-question", find(by_id), ["role", "policy"], covers=False, rules=(2, 19, 41), **directory)
    only = {"extensions": {"filter/1": {"issuers": [NODE]}}, "critical_extensions": ["filter/1"]}
    f("filter-narrows-empty-types", find(by_id, **only), ["policy"], rules=(19, 40, 41), **directory)
    f("filter-narrows-mixed-types", find("/0", types=["wwap.listing", "wwap.node"], **only), ["policy"], rules=(19, 40, 41), **directory)
    f("filter-without-matches", find(**only), [], rules=(19, 40, 41), **directory)
    f("filter", find(types=["wwap.listing"], extensions={"filter/1": {"max_price": {**listing()["price"], "amount": "100"}}}, critical_extensions=["filter/1"]), ["cheap"], rules=(40,))
    f("filter-asks-only-for-listings", find("/0", extensions={"filter/1": {"availability": ["open"]}}, critical_extensions=["filter/1"]), ["pumps", "valves", "warm", "cheap", "free-text"], rules=(40,))
    cases.append(case("another-mesh", [18], UNWANTED, node=wide, received=["pumps"], question=find(mesh="factory-7"), at=day(1)))
    directed = find(issuer=B, audience=NODE, **SIGNED)
    f("signed-question-at-its-audience", directed, ["pumps"], setup={**wide, "id": NODE}, received=["pumps"])
    cases.append(case("signed-question-at-another-node", [18], WRONG, node={**wide, "id": OTHER}, received=["pumps"],
                      question=directed, at=day(1)))
    cases.append(case("every-page", [19], {"pages": [[digest(records[n]) for n in page] for page in (["pumps", "valves"], ["cheap", "free-text"])]}, "Each further question has next of the answer before it in after, until more is false",
                      pages=True, node=wide, received=everything, question=find(limit=2), at=day(1)))
    cases.append(case("last-page-is-smaller", [19], {"pages": [[digest(records[n]) for n in page] for page in (["pumps", "valves", "cheap"], ["free-text"])]}, pages=True, node=wide, received=everything, question=find(limit=3), at=day(1)))
    q = find()
    resumed = lambda what, after, start, question=q: cases.append(case(what, [19], {"from": start}, question=question, after=after, order="o1"))
    resumed("goes-on", f"o1.17.{part(q)}", 17)
    resumed("no-after", None, 0)
    resumed("order-was-lost", f"o2.17.{part(q)}", 0)
    resumed("after-of-another-question", f"o1.17.{part(find(types=['wwap.node']))}", 0)
    resumed("other-nonce-and-limit-are-the-same-question", f"o1.17.{part(q)}", 17, find(nonce="another", limit=5, bytes=0))
    cases += [case(f"last-part-{i}", [19], {"last_part": part(question)}, part=True, question=question) for i, question in enumerate((q, {**q, "region": None}, find(types=["wwap.node"]), find(mesh="factory-7"),
              find(types=["wwap.listing"], extensions={"filter/1": {"kinds": ["answer"]}}, critical_extensions=["filter/1"])))]
    write("finds", "Questions to a node with this region. node.id names the answering node. Signatures count as checked. received names the records in the order in which it got them. evidence gives the canonical bytes of the evidence of a signer. In next only the last part is compared. order is the name of the present order of a node, and from the position at which it goes on, 0 for the beginning.", cases, records)


def founds():
    q, a, b = find(), listing(0), listing(0, issuer=B)
    body = lambda question=q, records=(a, b), sent=None, **k: {"record": found(question, records, **k), "with": list(records if sent is None else sent), "evidence": NONE}
    cases = []

    def f(what, expect, given, question=q, asked=NODE, rules=(19,)):
        cases.append(case(what, rules, expect, question=question, asked=asked, body=given, at=day(1)))
    uses = lambda *records: {"used": [digest(r) for r in records]}
    f("good", uses(a, b), body())
    f("nothing-found", uses(), body(records=()))
    cases.append(case("more-without-items", [19], {"used": []}, "The node stopped before it found anything", question=q, asked=NODE, body=body(records=(), region="/0", more=True), at=day(1)))
    f("not-every-body", uses(a), body(sent=[a]))
    signed = find(sign=True, issuer=C, audience=NODE, **SIGNED)
    f("signed", uses(a, b), body(signed, **SIGNED), signed)
    f("signature-is-missing", WRONG, body(signed), signed)
    f("body-without-evidence", FORM, without(body(), "evidence"))
    f("another-node", WRONG, body(), asked=OTHER)
    f("answer-to-another-question", WRONG, body(find(nonce="old")))
    f("record-under-another-key", WRONG, body(records=(a, listing(0, topics=["/ops/heat"]))))
    f("wrong-order", WRONG, body(sent=[b, a]))
    f("size", WRONG, {**body(), "record": {**found(q, (a, b)), "items": [{**found(q, (a,))["items"][0], "size": "1"}, found(q, (b,))["items"][0]]}})
    over = listing(0, expires_at=day(1))
    f("record-that-has-ended", uses(b), body(records=(over, b)), rules=(7,))
    f("covers-more-than-its-own-region", WRONG, body(region="68/5"))
    f("does-not-cover", uses(a, b), body(region="68/5", covers=False))
    f("covers-without-a-region-of-its-own", WRONG, body(region=None))
    offers = find(types=["wwap.listing"])
    f("a-directory-covers-listings", uses(a, b), body(offers, region="68/5"), offers, rules=(19, 41))
    only = {"extensions": {"filter/1": {"issuers": [A]}}, "critical_extensions": ["filter/1"]}
    filtered = find(**only)
    mixed = find("/0", types=["wwap.listing", "wwap.node"], **only)
    f("directory-covers-filtered", uses(a), body(filtered, (a,), region=None), filtered, rules=(19, 40, 41))
    f("directory-covers-filtered-empty", uses(), body(filtered, (), region=None), filtered, rules=(19, 40, 41))
    f("directory-covers-filtered-mixed", uses(a), body(mixed, (a,), region=None), mixed, rules=(19, 40, 41))
    f("filtered-item-must-be-listing", WRONG, body(mixed, (node(),), sent=()), mixed, rules=(19, 40))
    f("listing-does-not-match-filter", WRONG, body(filtered, (b,)), filtered, rules=(19, 40))
    few = find(limit=1)
    f("as-many-as-asked-for", uses(a), body(few, (a,)), few)
    f("more-than-asked-for", WRONG, body(few), few)
    f("more-records-than-items", WRONG, body(records=(a,), sent=[a, b]))
    nodes = find(types=["wwap.node"])
    f("another-type", WRONG, body(nodes, (a,)), nodes)
    small = find(bytes=10)
    f("more-bytes-than-asked-for", WRONG, body(small), small)
    exact = find(bytes=len(canonical(a)) + len(canonical(b)))
    f("exactly-the-bytes-asked-for", uses(a, b), body(exact), exact)
    # One first identity record. Its name is the digest of the record itself.
    suite = SIGNED["signatures"][0]["suite"]
    key = {"suite": suite, "key_id": core.key_id(suite, bytes(3)), "public_key": "AAAA"}
    mark = {"signatures": [{**SIGNED["signatures"][0], "key_id": key["key_id"]}]}
    first = {**base.first("mesh budget", 1, ["future-budget"], base.commitment(1, "future-budget-next")),
             "keys": [key], **mark}
    owner = digest(first)
    proof = {**NONE, "identity_records": [first]}
    offer = listing(0, issuer=owner, **mark)
    size = len(canonical(offer))
    both = size + len(canonical(first))
    for label, who, question, result in (
            ("unsigned-own-exact", owner, find(bytes=both), uses(offer)),
            ("unsigned-own-one-short", owner, find(bytes=both - 1), WRONG),
            ("signed-question-unsigned-answer", owner, find(issuer=B, audience=owner, bytes=size, **SIGNED), WRONG),
            ("signed-own-exact", owner, find(sign=True, bytes=size), uses(offer)),
            ("signed-own-one-short", owner, find(sign=True, bytes=size - 1), WRONG),
            ("signed-other-one-short", NODE, find(sign=True, bytes=both - 1), WRONG)):
        signature = (mark if who == owner else SIGNED) if question["sign"] else {}
        given = body(question, (offer,), issuer=who, **signature)
        given["evidence"] = proof
        f(label, result, given, question, who, (18, 19, 22))
    empty = find(sign=True, bytes=0)
    given = {**body(empty, (), issuer=owner, **mark), "evidence": proof}
    f("signed-empty-no-allowance", uses(), given, empty, owner, (18, 19, 22))
    whom = {**find(), "region": None}
    f("items-without-a-region", WRONG, body(whom, (a,), covers=False), whom)
    f("only-near", uses(), body(whom, (), covers=False), whom)
    f("covers-without-a-region", WRONG, body(whom, ()), whom)
    f("next-of-another-question", WRONG, body(next=f"o1.2.{part(nodes)}"))
    f("private-record", WRONG, body(records=({"type": "wwap.answer", "version": 1, "operation_key": "k", "issuer": A, "audience": B, "acceptance_digest": name("x"), "content": {"media_type": "text/plain", "size": "0", "digest": raw_digest(b"")}, "sources": [], "limits": [], "issued_at": day(0), **SIGNED},)), rules=(16, 19))
    write("founds", "Answers to questions. asked is the node that was asked, and used names the records that the asker uses. The signatures count as checked.", cases)


def filters():
    price = lambda amount, asset="fiat:EUR", exponent=2: {"asset_id": asset, "exponent": exponent, "amount": str(amount)}
    records = {"full": listing(facts={"urn:example:seats": 40, "urn:example:colour": "blue"}, evidence=[{"kind": "wwap.observation", "digest": name("o")}]), "little": listing(price=None, languages=[], places=[])}
    seats = lambda op, value, name_="urn:example:seats": {"name": name_, "op": op, "value": value}
    rows = [("kind", {"kinds": ["answer"]}, True), ("other-kind", {"kinds": ["module"]}, False), ("one-of-two", {"kinds": ["answer", "module"]}, True), ("availability", {"availability": ["closed"]}, False), ("place", {"places": ["DE-BY"]}, True),
            ("wider-place-is-another-text", {"places": ["DE"]}, False), ("language", {"languages": ["en", "fr"]}, True), ("language-in-capitals-is-another-text", {"languages": ["EN"]}, False), ("evidence", {"evidence": ["wwap.observation"]}, True), ("issuer", {"issuers": [B]}, False),
            ("price-equal", {"max_price": price(500)}, True), ("price-lower", {"max_price": price(499)}, False), ("other-asset", {"max_price": price(900, "fiat:CHF")}, False), ("other-exponent", {"max_price": price(5000, exponent=3)}, False),
            ("fact-equal", {"facts": [seats("eq", 40)]}, True), ("fact-at-least", {"facts": [seats("ge", 41)]}, False), ("fact-at-most", {"facts": [seats("le", 40)]}, True), ("fact-above-the-most", {"facts": [seats("le", 39)]}, False), ("fact-as-text", {"facts": [seats("eq", "40")]}, False), ("fact-of-text", {"facts": [seats("eq", "blue", "urn:example:colour")]}, True),
            ("text-has-no-order", {"facts": [seats("ge", 1, "urn:example:colour")]}, False), ("fact-that-is-missing", {"facts": [seats("le", 5, "urn:example:doors")]}, False), ("both-facts", {"facts": [seats("ge", 40), seats("eq", "blue", "urn:example:colour")]}, True), ("one-of-two-facts", {"facts": [seats("ge", 50), seats("eq", "blue", "urn:example:colour")]}, False),
            ("every-member-has-to-match", {"kinds": ["answer"], "languages": ["fr"]}, False)]
    cases = [case(what, [40], {"matches": yes}, filter=rule, listing="full") for what, rule, yes in rows]
    cases += [case("left-out-" + what, [40], {"matches": False}, filter=rule, listing="little") for what, rule in (("price", {"max_price": price(500)}), ("language", {"languages": ["de"]}), ("place", {"places": ["IS"]}), ("evidence", {"evidence": ["wwap.observation"]}))]
    write("filters", "Whether a listing matches the value of filter/1.", cases, records)


def bodies():
    body = lambda records=(), objects=(), **k: {"evidence": NONE, "records": list(records), "objects": [b64(o) for o in objects], "receipt": False, **k}
    a, b = listing(0), node()
    p = lambda what, expect, given, **k: case("put-" + what, [21, 22], expect, operation="put", body=given, **k)
    each = [b"piece %d" % i for i in range(17)]
    writers, members = [name("writer %d" % i) for i in range(5)], sorted(name("member %d" % i) for i in range(13))
    later = {"book": name("book"), "previous": name("term before"), "term": "1", "issuer": writers[0], "members": members, "quorum": 9, "enter_by": day(3), "nonce": "n1", "issued_at": day(1)}
    book = book_record(writers=writers, **later)
    consents = [consent(who, book) for who in writers[1:] + members]
    people = lambda word, n: sorted(name(f"{word} {i}") for i in range(n))
    largest = book_record(**{**later, "writers": [name("writer %d" % i) for i in range(16)], "standby": people("standby member", 13), **GUARDED})  # its change was agreed, and a rescue completes it (LDG-060)
    end = {"size": "812", "root": name("root of the ended term")}
    beside = [consent(who, largest) for who in largest["writers"][1:] + members + largest["standby"] + people("member before", 13)] + [cosign(who, *what, largest["book"], end) for word, what in (("member before", ("stop", largest)), ("standby member before", ("rescue", largest))) for who in people(word, 13)]
    assert len(beside) == 80
    result = {"name": digest(a), "status": "kept", "code": None, "known": None}
    reply = lambda what, expect, *results, sent=body([a]), **k: case("put-reply-" + what, [21, 22], expect, operation="put", body=sent, reply={"results": list(results), "held": None, "evidence": NONE, **k})
    g = lambda what, expect, data, name_=None, given=None: case("get-" + what, [1, 22], expect, operation="get", body={"name": name_ or raw_digest(data)}, reply=given or {"name": name_ or raw_digest(data), "bytes": b64(data)})
    told = {"report_id": "Hq7sT2vN4xZ8bK1mW5cR9y", "about": {"object": digest(a)}, "class": "fraud", "reason": "The summary promises a certificate that does not exist", "reply_to": None}
    t = lambda what, expect, **k: case("report-" + what, [67], expect, operation="report", body={**told, **k})
    answer = {"report_id": told["report_id"], "state": "received", "at": day(1), "text": None}
    r = lambda what, expect, **k: case("report-reply-" + what, [67], expect, operation="report", body=told, reply={**answer, **k})
    write("bodies", "names are the names in the order of the results of put. fill adds objects of these sizes, and each repeats the byte with its own position.", [
        p("records-and-objects", {"names": [digest(b), digest(a), raw_digest(b"x")]}, body([b, a], [b"x"])), p("sixteen", {"names": [raw_digest(o) for o in each[:16]]}, body(objects=each[:16])),
        p("a-parcel", {"names": [digest(parcel())]}, body([parcel()], receipt=True)), p("nothing", FORM, body()), p("seventeen", FORM, body([a], each[:16])), p("a-book-with-17-consents", {"names": [digest(r) for r in [book, *consents]]}, body([book, *consents])), p("16-consents-without-their-book", FORM, body([a, *consents[:16]])), p("a-book-with-17-consents-and-16-others", FORM, body([book, *consents], each[:16])),
        p("16-statements-of-a-rescue-without-its-book-record", FORM, body([a, *beside[-16:]])), {**p("more-than-anybody-can-say-about-one-term", FORM, body([largest, *beside, consent(OTHER, largest)])), "note": "81 records come with the book record, and at most 80 people can have something to say about it"},
        p("without-receipt", FORM, without(body([a]), "receipt")), p("record-without-type", FORM, body([without(a, "type")])),
        p("empty-object", FORM, body(objects=[b""])), p("largest", {"names": [raw_digest(bytes([i]) * 262144) for i in range(4)]}, body(), fill=[262144] * 4), p("one-byte-above", LARGE, body(), fill=[262144] * 4 + [1]), p("one-object-above", LARGE, body(), fill=[262145]), p("one-name-twice", {"names": [raw_digest(b"x")] * 2}, body(objects=[b"x", b"x"])),
        reply("kept", OK, result), reply("refused-with-the-mark", OK, {**result, "status": "refused", "code": "NOT_CURRENT", "known": name("newer")}), reply("other-status", FORM, {**result, "status": "stored"}), reply("refused-without-a-code", FORM, {**result, "status": "refused"}), reply("kept-with-a-code", FORM, {**result, "code": "NOT_CURRENT"}), reply("kept-with-a-mark", FORM, {**result, "known": name("newer")}), reply("without-held", FORM, result, held=0), reply("a-book-with-17-consents", OK, *({**result, "name": digest(r)} for r in [book, *consents]), sent=body([book, *consents])),
        {**reply("the-largest-change-of-a-term", OK, *({**result, "name": digest(r)} for r in [largest, *beside, *map(node, range(15))]), sent=body([largest, *beside, *map(node, range(15))])), "note": "16 objects, and 54 consents, 13 statements stop and 13 statements rescue about the first one"},
        reply("one-result-for-two-objects", WRONG, result, sent=body([a, b])), reply("two-results-for-one-object", WRONG, result, {**result, "name": digest(b)}),
        reply("results-in-another-order", WRONG, {**result, "name": digest(b)}, result, sent=body([a, b])), reply("receipt", OK, result, sent=body([a], receipt=True), held=held(count=1, root=tree([digest(a)])[0])),
        g("bytes", {"object": "bytes"}, b"WWAP"), g("record", {"object": "record"}, canonical(a), digest(a)), g("bytes-in-another-encoding", FORM, b"WWAP", given={"name": raw_digest(b"WWAP"), "bytes": "V1dBUA=="}), g("other-bytes", WRONG, b"WWAP", raw_digest(b"other")), g("other-name-in-the-reply", WRONG, b"WWAP", raw_digest(b"other"), {"name": raw_digest(b"WWAP"), "bytes": b64(b"WWAP")}),
        t("good", OK), t("about-a-listing", OK, about=about(a, True)), t("about-an-issuer", OK, about={"issuer": A, "listing_id": None}), t("class-with-a-uri", OK, **{"class": "urn:example:out-of-date"}), t("with-an-address", OK, reply_to="reports@example.org"), t("short-identifier", FORM, report_id="Hq7sT2vN4xZ8bK1mW5cR9"),
        t("with-a-file", FORM, file=b64(b"picture")), t("without-a-reason", FORM, reason=""), t("longest-reason", OK, reason="\u00fc" * 2000), t("reason-is-too-long", FORM, reason="\u00fc" * 2001), t("about-two-things", FORM, about={**about(a), **about(a, True)}), t("issuer-alone", FORM, about={"issuer": A}), t("with-an-identity", FORM, issuer=B), t("objection-with-the-object", FORM, **{"class": "objection", "object": b64(canonical(a))}),
        r("received", OK), r("refused-with-a-text", OK, state="refused", text="Thank you"), r("another-state", FORM, state="deleted"), r("another-report", WRONG, report_id="Hq7sT2vN4xZ8bK1mW5cR9z"), r("text-is-too-long", FORM, text="x" * 1001),
    ])


# 2 and 6.3 Levels, groups and near
def levels():
    cases = [case("order", [20], {"order": [["a/3", "b/4", "8/1", "b5/8"], ["a4/6"], ["9/4"], ["c/2"], ["/0"], ["0/1", None]], "fitting": ["a/3", "b/4", "8/1", "b5/8"]}, region="b5/8", reference_bits=3, nodes=["0/1", "a/3", "/0", "c/2", "9/4", "b/4", "8/1", "a4/6", "b5/8", None]),
             case("order-with-one-more-reference-bit", [20], {"order": [["a/3", "b/4", "b5/8"], ["a4/6"], ["9/4"], ["8/1"], ["c/2"], ["/0"], ["0/1", None]], "fitting": ["a/3", "b/4", "b5/8"]}, "8/1 covers the key but is now too wide to fit. It comes before c/2, which shares as many bits",
                  region="b5/8", reference_bits=4, nodes=["0/1", "a/3", "/0", "c/2", "9/4", "b/4", "8/1", "a4/6", "b5/8", None]),
             case("whole-space-fits-in-a-small-network", [20], {"order": [["/0"], ["c/2"], ["0/1"]], "fitting": ["/0"]}, region="b5/8", reference_bits=2, nodes=["0/1", "/0", "c/2"])]
    bits = lambda what, n, own, *texts: cases.append(case(what, [20, 38], {"reference_bits": n}, own=own, regions=list(texts)))
    bits("own-region-counts", 5, "68/5", "/0", "/0", "8/1")
    bits("median", 4, None, "80/7", "a/4", "0/3")
    bits("lower-median", 3, None, "80/7", "a/4", "0/3", "0/1")
    bits("contacts-without-a-region-do-not-count", 3, None, None, None, "0/3")
    bits("nobody", 0, None)
    c = lambda n, where, group, **k: {"id": f"c{n}", "region": where, "group": group, **k}
    twelve = [c(1, "0/1", "g1"), c(2, "a/3", "g2"), c(3, "a/3", "g2"), c(4, "a/3", "g2"), c(5, "c/2", "g3"), c(6, "9/4", "g4"), c(7, "a/3", "g5"), c(8, "/0", "g6"), c(9, "a/3", "g7"), c(10, "a/3", "g8"), c(11, "0/1", "g9"), c(12, "a/3", "g10")]
    ids = lambda *n: [f"c{i}" for i in n]
    f = lambda what, expect, contacts_, drawn, region="b5/8", note=None: cases.append(case(what, [20], {"near": expect}, note, contacts=contacts_, region=region, reference_bits=3, drawn=drawn))
    drawn = ids(12, 4, 8, 10, 11, 7, 9, 1, 2, 3, 5, 6)
    f("two-parts", ids(2, 3, 6, 5, 1, 12, 10, 7, 9, 8, 11), twelve, drawn, note="c4 is the third of its address group. The first five come from the half that is known longest")
    f("few-address-groups", ids(2, 3, 4, 6, 5, 1, 12, 10, 7, 9, 8, 11), [{**x, "group": "g" + str(i % 5)} for i, x in enumerate(twelve)], drawn, note="The contacts lie in 5 groups, so the limit of 2 does not hold")
    f("odd-number", ids(2, 1, 4), [c(1, "0/1", "g1"), c(2, "a/3", "g2", answered=86399), c(3, "a/3", "g3", answered=86400), c(4, "a/3", "g4")], ids(4, 3, 2, 1), note="c3 answered last 24 hours ago, so not within them. Of the other three, two are the half known longest")
    twenty = [c(i, "a/3", f"g{i}") for i in range(1, 21)]
    f("sixteen-places", ids(1, 2, 3, 4, 5, 6, 7, 8, 20, 19, 18, 17, 16, 15, 14, 13), twenty, ids(*range(20, 0, -1)))
    mixed = [c(i, "a/3" if i <= 10 or i == 20 else "0/1", f"g{i}") for i in range(1, 21)]
    f("drawn-first-and-then-put-in-order", ids(1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17), mixed, ids(11, 12, 13, 14, 9, 15, 16, 17, 18, 19, 10, 20), note="c10 and c20 have a higher level than c11, but they were drawn too late for the 8 other places")
    f("no-region", ids(12, 4, 8, 10, 11, 7, 9, 1, 2, 5, 6), twelve, drawn, None, "Only the draw and the address groups count")
    f("nobody-known", [], [], [])
    write("levels", "order has the regions of nodes by level for this question, the highest first. Those of one level stand together in the order of nodes. contacts are in the order in which the node learned to know them, answered is the number of seconds since their last answer, and drawn is the order of the random draw.", cases)


def addresses():
    f = lambda what, binding, address, group, allowed=True, **k: case(what, [28], {"group": group, "allowed": allowed}, binding=binding, address=address, **k)
    write("addresses", "The address group of the address that is used, or of the binding when it has none, and whether a node of the mesh public opens a connection to it because a remote record names it. came_from is the address at the other end of the connection that brought the record, and opened tells whether the node opened this connection.", [
        f("private-from-itself", "https", "192.168.1.7", "192.168.0.0/16", came_from="192.168.1.7", opened=False), f("private-from-a-neighbour-that-the-node-asked", "https", "192.168.1.7", "192.168.0.0/16", came_from="192.168.1.1", opened=True),
        f("private-from-a-neighbour-that-came", "https", "192.168.1.7", "192.168.0.0/16", False, came_from="192.168.1.1", opened=False), f("private-of-another-range", "https", "10.1.2.3", "10.1.0.0/16", False, came_from="192.168.1.1", opened=True),
        f("private-from-far-away", "https", "192.168.1.7", "192.168.0.0/16", False, came_from="198.51.100.7", opened=True), f("loopback-from-itself", "https", "127.0.0.1", "127.0.0.0/16", False, came_from="127.0.0.1", opened=True),
        f("ipv4", "https", "198.51.100.7", "198.51.0.0/16"), f("ipv6", "https", "2001:db8:12:3456::1", "2001:db0::/28"), f("ipv6-other-group", "https", "2001:dc8::1", "2001:dc0::/28"), f("ipv4-in-ipv6", "https", "::ffff:198.51.100.7", "198.51.0.0/16"), f("ipv4-behind-a-translator", "https", "64:ff9b::c633:6407", "198.51.0.0/16"),
        f("mailbox", "mailbox", None, "mailbox"), f("bundles", "bpv7", None, "bpv7"),
        *(f(what, "https", address, group, False) for what, address, group in (("this-host", "0.0.0.0", "0.0.0.0/16"), ("private-10", "10.1.2.3", "10.1.0.0/16"), ("private-172", "172.31.0.1", "172.31.0.0/16"), ("private-192", "192.168.1.1", "192.168.0.0/16"), ("shared", "100.64.0.1", "100.64.0.0/16"),
            ("loopback", "127.0.0.1", "127.0.0.0/16"), ("link-local", "169.254.10.10", "169.254.0.0/16"), ("multicast", "224.0.0.251", "224.0.0.0/16"), ("private-in-ipv6", "::ffff:10.1.2.3", "10.1.0.0/16"), ("loopback-6", "::1", "::/28"), ("unspecified-6", "::", "::/28"), ("private-6", "fd00::1", "fd00::/28"),
            ("link-local-6", "fe80::1", "fe80::/28"), ("multicast-6", "ff02::fb", "ff02::/28"))), f("next-to-private-172", "https", "172.32.0.1", "172.32.0.0/16"), f("next-to-shared", "https", "100.128.0.1", "100.128.0.0/16")])


# 7 Joining
def contacts():
    pin, other = name("tls key"), name("other tls key")
    good = {"pins": [pin], "tls_key": pin, "records_verified": True, "address_in_record": True, "signed_fresh_nonce": False, "answered": True}
    f = lambda what, contact, private, rules=(26,), **k: case(what, rules, {"contact": contact, "private": private}, **{**good, **k})
    cases = [f("pin", True, True), f("pin-and-signature", True, True, signed_fresh_nonce=True), f("second-pin", True, True, pins=[other, pin]), f("another-key", False, False, (9, 26), tls_key=other), f("another-key-with-a-good-signature", False, False, (9, 26), tls_key=other, signed_fresh_nonce=True),
             f("signature-without-a-pin", True, False, pins=[], signed_fresh_nonce=True), f("neither", False, False, pins=[]), f("records-not-verified", False, False, records_verified=False), f("address-is-not-in-the-record", False, False, address_in_record=False), f("no-good-answer", False, False, answered=False)]
    here = "https://192.0.2.10:8443"
    https = lambda address, *pins: {"binding": "https", "address": address, "pins": list(pins)}
    post = {"binding": "mailbox", "address": OTHER, "pins": []}
    local = lambda what, contact, private, *at, tls_key=pin, signed=False, rules=(26, 30), yes=True, note=None: cases.append(case(what, rules, {"contact": contact, "private": private}, note, at=list(at), address="https://host-7.local:40123" if yes else here, local=yes, tls_key=tls_key, signed_fresh_nonce=signed))
    local("local-link-and-a-pin-of-the-record", True, True, https("https://node.example"), https(here, other, pin), note="The record does not have the local address. The pins of its https locators count there")
    local("local-link-and-another-key", False, False, https(here, pin), tls_key=other, signed=True)
    local("local-link-to-a-node-behind-a-mailbox", True, False, post, signed=True, note="Without a pin the node signs a fresh nonce")
    local("local-link-without-a-signature", False, False, post)
    local("pin-of-another-locator", False, False, https("https://node.example", pin), https(here, other), rules=(26,), yes=False, note="Away from the local link only the pins of the locator count that was used")
    local("address-of-another-node", False, False, https("https://node.example", pin), rules=(26,), yes=False)
    lost = lambda what, yes, questions, others=(400, 1000): cases.append(case(what, [32], {"loses_place": yes}, questions=[[second, reply] for second, reply in questions], another_answers=list(others)))
    lost("three-failures-in-ten-minutes", True, [(0, None), (300, None), (600, None)])
    lost("three-failures-too-fast", False, [(0, None), (300, None), (599, None)])
    lost("two-failures", False, [(0, None), (900, None)])
    lost("an-error-code-is-no-failure", False, [(0, None), (300, None), (600, "BUSY"), (900, None), (1200, None)])
    lost("an-answer-begins-again", True, [(0, None), (300, "answer"), (600, None), (900, None), (1200, None)])
    lost("nobody-answers", False, [(0, None), (300, None), (600, None), (7200, None)], ())
    c = lambda n, where, group, since: {"id": f"c{n}", "region": where, "group": group, "since": since}
    cases += [case(what, [32], {"loses_place": yes}, questions=[[second, None] for second in failed], another_answers=others) for what, yes, failed, others in (
        ("another-answered-before-the-second-failure", False, [0, 300, 600], [250]), ("another-answered-before-the-third-failure", True, [0, 300, 600], [500]), ("another-answered-before-the-fourth-failure", True, [0, 300, 600, 900], [250, 700]))]
    spread = [c(100 + i, "8/1", f"s{i}", 5) for i in range(8)]
    full_ = [c(i, "70/5", f"g{i}", 100 + i) for i in range(16)]
    new = lambda what, kept, dropped, have, one, own="68/5", rules=(32,): cases.append(case(what, rules, {"kept": kept, "dropped": dropped}, own=own, contacts=have, new=one))
    new("free-place", True, [], spread, c(1, "70/5", "g1", 200))
    new("third-of-its-group", False, [], spread + [c(1, "70/5", "g1", 100), c(2, "78/5", "g1", 100)], c(3, "70/6", "g1", 200))
    new("third-of-its-group-in-another-list", True, [], spread + [c(1, "70/5", "g1", 100), c(2, "78/5", "g1", 100)], c(3, "0/2", "g1", 200))
    new("group-limit-with-seven-groups", True, [], spread[:6] + [c(1, "70/5", "g1", 100), c(2, "78/5", "g1", 100)], c(3, "70/6", "g1", 200))
    new("group-limit-with-eight-groups", False, [], spread[:7] + [c(1, "70/5", "g1", 100), c(2, "78/5", "g1", 100)], c(3, "70/6", "g1", 200))
    new("known-as-long-as-the-newest", False, [], spread + full_, c(20, "70/5", "g20", 115))
    new("full-list", False, [], spread + full_, c(20, "70/5", "g20", 300))
    new("known-longer-than-the-newest", True, ["c15"], spread + full_, c(20, "70/5", "g20", 50), rules=(32, 29))
    new("sixteen-for-a-neighbour-and-48-for-the-own-region", True, [], spread + full_, c(20, "6/3", "g20", 300))
    own48 = [c(i, "68/5", f"g{i}", 100 + i) for i in range(48)]
    new("own-list-is-full", False, [], own48, c(50, "68/7", "g50", 300))
    others = [c(60 + i, "8/1", f"s{i}", 5) for i in range(7)]
    new("village-with-48-contacts", True, ["c47"], [c(i, "68/5", "village", 100 + i) for i in range(48)] + others, c(50, "68/7", "g50", 300))
    new("third-of-its-group-gives-way-first", True, ["c2"], [c(i, "68/5", "village", 1 + i) for i in range(3)] + own48[3:] + others, c(50, "68/7", "g50", 300))
    new("contact-without-a-region-takes-no-other-first", True, ["c47"], [c(0, None, "g0", 1)] + own48[1:], c(50, None, "g50", 50))
    new("wider-region-is-in-the-own-list", False, [], own48, c(50, "/0", "g50", 300))
    new("contact-without-a-region", True, [], spread, c(1, None, "g1", 200))
    new("contact-without-a-region-gives-way", True, ["c49"], own48[:47] + [c(49, None, "g49", 1)], c(50, "68/7", "g50", 300))
    new("contact-without-a-region-in-a-full-list", False, [], own48, c(50, None, "g50", 300))
    new("node-without-a-region", True, [], [c(i, "8/1", f"g{i}", i) for i in range(31)], c(40, None, "g40", 200), None)
    new("node-without-a-region-has-32-places", False, [], [c(i, "8/1", f"g{i}", i) for i in range(32)], c(40, "0/1", "g40", 200), None)
    lost("another-answers-at-the-penultimate-failure", False, [(0, None), (300, None), (600, None)], (300,))
    lost("another-answers-at-the-final-failure", False, [(0, None), (300, None), (600, None)], (600,))
    retained = [c(i, "70/5", "g1", 10 + i) for i in range(3)]
    new("group-limit-before-displacement", False, [], full_[:15] + [c(15, "70/5", "g0", 115)], c(16, "70/5", "g0", 1))
    new("same-place-after-the-group-limit-begins", True, [], spread + retained, c(2, "78/5", "g1", 200))
    new("refresh-in-another-list-needs-a-place", False, [], spread + retained + [c(10, "0/2", "g1", 6)], c(10, "70/5", "g1", 300))
    new("refresh-in-another-group-needs-a-place", False, [], spread + retained + [c(10, "70/5", "g2", 6)], c(10, "70/5", "g1", 300))
    cases.append(case("keep-short-recent-contacts", [29], {"forgotten": [1]}, former_seconds=[60, 1] + [50] * 511 + [0] * 512))
    cases.append(case("keep-the-later-departure-on-a-tie", [29], {"forgotten": [0]}, former_seconds=[50] * 513 + [0] * 512))
    write("contacts", "Whether a node is a proven contact, and whether private records may go over this connection. at has the locators of its node record, address the one that was used, and local tells whether the local link gave it. questions has the second of each question and what came: an answer, an error code, or null for nothing that is well-formed. another_answers has the seconds in which another contact answered. own is the region of the node, and since the time from which a contact is known. new may update an existing id. dropped lists other contacts displaced by it. former_seconds gives the time from first proof to last answer for each former contact in order of departure. None has returned or expired. forgotten lists their zero-based positions in ascending order.", cases)


def sources():
    got = lambda **k: {"sources": k}
    ask_a = [step("introduced", got(a=["card 1"]), nodes=["a"], source="card 1")]
    turn = lambda who, drawn=("a", "b", "c", "d", "e", "z"), **k: step("next-candidate", {"tried": who}, drawn=list(drawn), **k)
    write("sources", "The sources of each node, sorted, and which candidate is tried next.", [
        story("node-records-make-candidates", [28], ask_a + [step("records-from", got(b=["card 1"]), nodes=["b"], by="a"), step("records-from", got(c=[]), nodes=["c"], group="g1"), turn("b"), turn("c"), turn(None)], "A record from a stranger brings no source"),
        story("strangers-count-as-one-source", [28], [step("records-of-strangers", {"places": 256}, count=300, groups=150)] + ask_a + [step("named-many", {"places": 512}, count=300, by="a")]),
        story("order-of-the-candidates", [28], ask_a + [step("named-by", got(b=["card 1"], c=["card 1"], d=["card 1"]), nodes=["b", "c", "d"], by="a"), step("records-from", got(d=["card 1"], e=["card 1"]), nodes=["d", "e"], by="a"),
              turn("e", ("e", "c", "b", "d")), turn("b", ("c", "b", "d")), turn("d", ("c", "d")), turn("c", ("c",)), turn(None)], "Those with a verified node record are drawn at random, the others follow in the order of naming, and the two kinds take turns. Each one leaves the list at its turn"),
        story("records-do-not-shut-out-names", [28], ask_a + [step("named-by", got(b=["card 1"], c=["card 1"]), nodes=["b", "c"], by="a"), step("records-of-strangers", {"places": 6}, count=4, groups=2)]
              + [turn(who, [f"stranger-{i}" for i in (2, 0, 3, 1)]) for who in ("stranger-2", "b", "stranger-0", "c", "stranger-3", "stranger-1", None)], "When one kind is used up, the other goes on alone"),
        story("a-turn-without-a-place", [28], ask_a + [step("named-by", got(b=["card 1"]), nodes=["b"], by="a"), step("records-from", got(d=["card 1"], e=["card 1"]), nodes=["d", "e"], by="a"), turn("b", ("d", "e"), no_place=["d"]), turn("e", ("e",)), turn(None)], "d leaves the list at its turn without being tried, so the names are next"),
        story("two-places-for-one-address-group", [28], [step("records-of-strangers", {"places": 2}, count=300, groups=1), step("records-from", got(b=[], c=[]), nodes=["b", "c", "d"], group="h"), turn("b", ("b", "stranger-0", "stranger-1", "c")), step("records-from", got(d=[]), nodes=["d", "e"], group="h")] + ask_a
              + [step("records-from", got(e=["card 1"]), nodes=["e"], by="a")], "b leaves the list at its turn, so h has a place again. What a contact brings does not count here"),
        story("a-busy-candidate-stays", [28], ask_a + [step("named-by", got(b=["card 1"], c=["card 1"]), nodes=["b", "c"], by="a"), turn("b", busy=["b"]), turn("c", waits=["b"]), turn(None, waits=["b"]), turn("b"), turn(None)], "While the wait of b runs, others have their turn. Then it is asked again, and this time nobody answers"),
        story("a-person-comes-first", [28], ask_a + [step("records-from", got(b=["card 1"], c=["card 1"]), nodes=["b", "c"], by="a"), step("introduced", got(z=["card 2"]), nodes=["z"], source="card 2"), turn("z"), turn("b", waits=["z"]), turn("z"), turn("z", proves=["z"]), turn("c"), turn(None)], "z stays until it is proven. While its wait runs, others have their turn"),
        story("no-place-for-it", [28], ask_a + [step("named-by", got(b=["card 1"], c=["card 1"]), nodes=["b", "c"], by="a"), turn("c", no_place=["b"]), turn(None)], "b leaves the list without being tried"),
        story("a-candidate-makes-room", [28], ask_a + [step("named-many", {"places": 256}, count=300, by="a"), turn("a-0", ()), step("named-many", {"places": 255}, count=0, by="a"), step("named-by", got(b=["card 1"]), nodes=["b", "c"], by="a")]),
        story("card-and-what-its-node-names", [25], [step("introduced", got(a=["card 1"]), nodes=["a"], source="card 1"), step("named-by", got(b=["card 1"], c=["card 1"]), nodes=["b", "c"], by="a"), step("named-by", got(d=["card 1"]), nodes=["d"], by="c")]),
        story("second-card", [25], [step("introduced", got(a=["card 1"]), nodes=["a"], source="card 1"), step("named-by", got(b=["card 1"]), nodes=["b"], by="a"), step("introduced", got(z=["card 2"]), nodes=["z"], source="card 2"), step("named-by", got(b=["card 1"], y=["card 2"]), nodes=["b", "y"], by="z"),
                                    step("introduced", got(b=["card 1", "card 2"]), nodes=["b"], source="card 2")], "Being named once more is no introduction. A second card is one"),
        story("later-source-is-not-passed-back", [25], [step("introduced", got(a=["card 1"]), nodes=["a"], source="card 1"), step("named-by", got(b=["card 1"]), nodes=["b"], by="a"), step("introduced", got(a=["card 1", "card 2"]), nodes=["a"], source="card 2"),
                                                        step("named-by", got(b=["card 1"], c=["card 1", "card 2"]), nodes=["b", "c"], by="a")]),
        story("node-in-a-pack-has-no-preference", [25, 28], [step("introduced", got(a=["card 1"]), nodes=["a"], source="card 1"), step("next-candidate", {"tried": "a"}, drawn=[], proves=["a"]), step("introduced", got(x=["pack 1"]), nodes=["x"], source="pack 1", pack=True),
              step("records-from", got(y=["card 1"]), nodes=["y"], by="a"), step("next-candidate", {"tried": "y"}, drawn=["x", "y"]), step("next-candidate", {"tried": "x"}, drawn=[]), step("next-candidate", {"tried": None}, drawn=[])], "x leaves the list at its turn, although a person gave the pack"),
        story("candidate-is-named-by-a-person-too", [25, 28], [step("introduced", got(a=["card 1"]), nodes=["a"], source="card 1"), step("named-by", got(b=["card 1"], c=["card 1"]), nodes=["b", "c"], by="a"), step("introduced", got(c=["card 1", "card 2"]), nodes=["c"], source="card 2"),
              step("next-candidate", {"tried": "c"}, drawn=[]), step("next-candidate", {"tried": "b"}, drawn=[], waits=["c"]), step("next-candidate", {"tried": "c"}, drawn=[], proves=["c"]), step("next-candidate", {"tried": None}, drawn=[])]),
        story("former-contact-is-named-again", [25, 28], [step("introduced", got(a=["card 1"], z=["card 1"]), nodes=["a", "z"], source="card 1"), step("named-by", got(), nodes=[], by="a"), step("introduced", got(z=["card 1", "card 2"]), nodes=["z"], source="card 2"), step("named-by", got(), nodes=[], by="z"),
              step("loses-its-place", node="a"), step("next-candidate", {"tried": None}, drawn=[]), step("named-by", got(a=["card 1"]), nodes=["a"], by="z"), step("next-candidate", {"tried": "a"}, drawn=[])], "z names it at a new address. It keeps its own sources"),
        story("one-source-fills-256-places", [28], [step("introduced", got(a=["card 1"]), nodes=["a"], source="card 1"), step("named-many", {"places": 256}, count=10000, by="a"), step("introduced", got(z=["card 2"]), nodes=["z"], source="card 2"), step("named-many", {"places": 512}, count=10000, by="z")]),
        story("card-when-all-places-are-full", [25, 28], [step("introduced", got(**{f"n{i}": [f"card {i}"]}), nodes=[f"n{i}"], source=f"card {i}") for i in range(5)] + [step("named-many", {"places": n}, count=10000, by=f"n{i}") for i, n in enumerate((260, 515, 770, 1024, 1024))]
              + [step("named-by", got(), nodes=["late"], by="n4"), step("introduced", got(friend=["card 5"]), nodes=["friend"], source="card 5")], "A contact names one more node in vain. The node on a new card is kept"),
        story("addresses-from-a-person-come-first", [28], [step("addresses", {"tried": [f"https://192.0.2.{i}:8443" for i in tried]}, node="b", at=[f"https://192.0.2.{i}:8443" for i in at], person=person) for at, person, tried in (([1], False, [1]), ([2], True, [2, 1]), ([3, 2], False, [2, 1, 3]))]),
        story("all-places", [28], [step("introduced", got(**{f"n{i}": [f"card {i}"]}), nodes=[f"n{i}"], source=f"card {i}") for i in range(5)] + [step("named-many", {"places": n}, count=10000, by=f"n{i}") for i, n in enumerate((260, 515, 770, 1024, 1024))])])


def states():
    c = lambda i, group=None, source="card 1", pin=True, answered=60: {"id": f"c{i}", "group": group or f"g{i}", "sources": [source] if isinstance(source, str) else source, "pin": pin, "answered": answered}
    good = [c(1), c(2), c(3), c(4, source="card 2")]
    f = lambda what, state, reasons, contacts_, on=True, own=True, back=3: case(what, [27], {"state": state, "reasons": reasons}, on=on, contacts=contacts_, own_record=own, read_back=back)
    write("states", "Each contact is already proven. answered is the number of seconds since its last answer. confirmed gives the seconds since confirmation. before_the_start marks an answer from before the program started. pin says whether the TLS key matched a pin. read_back counts covering nodes that returned the own record less than 24 hours ago. In its place, returned gives the seconds since the last such return by each covering node. Negative values in answered or returned mark stored times ahead of the confirmed time. Give state and the ordered list of reasons.", [
        f("joined", "joined", [], good), f("off", "off", [], good, on=False), f("off-without-contacts", "off", [], [], on=False), f("nobody", "seeking", ["FEW_CONTACTS", "FEW_NETWORKS", "SINGLE_SOURCE", "NOT_FINDABLE"], [], back=0),
        f("contacts-that-are-silent", "seeking", ["FEW_CONTACTS"], [{**x, "answered": 1801} for x in good]), f("answered-1799-seconds-ago", "joined", [], [{**x, "answered": 1799} for x in good]), f("answered-30-minutes-ago", "seeking", ["FEW_CONTACTS"], [{**x, "answered": 1800} for x in good]),
        *(case(f"answer-ahead-of-a-time-confirmed-{ago}-seconds-ago", [27, 31], {"state": state, "reasons": reasons}, on=True, contacts=[c(1, answered=-315360000)] + good[1:], own_record=True, read_back=3, confirmed=ago) for ago, state, reasons in ((1799, "joined", []), (1800, "linked", ["FEW_CONTACTS"]), (1801, "linked", ["FEW_CONTACTS"]))),
        f("three-contacts", "linked", ["FEW_CONTACTS"], good[1:]), f("two-address-groups", "linked", ["FEW_NETWORKS"], [c(1, "g1"), c(2, "g1"), c(3, "g2"), c(4, "g2", "card 2")]), f("three-address-groups", "joined", [], [c(1, "g1"), c(2, "g1"), c(3, "g2"), c(4, "g3", "card 2")]),
        f("one-source", "linked", ["SINGLE_SOURCE"], [c(i) for i in range(20)]), f("one-node-with-two-sources", "joined", [], [c(1), c(2), c(3), c(4, source=["card 1", "card 2"])]), f("second-source-is-silent", "linked", ["SINGLE_SOURCE"], [c(1), c(2), c(3), c(4), c(5, source="card 2", answered=86400)]), f("second-source-answered-86399-seconds-ago", "joined", [], [c(1), c(2), c(3), c(4), c(5, source="card 2", answered=86399)]),
        f("second-source-answered-before-the-start", "joined", [], [c(1), c(2), c(3), c(4), {**c(5, source="card 2", answered=1700), "before_the_start": True}]), f("live-contacts-from-before-the-start", "joined", [], [{**x, "before_the_start": True} for x in good]),
        f("third-address-group-hours-ago", "joined", [], [c(1, "g1"), c(2, "g1"), c(3, "g2"), c(4, "g2", "card 2"), c(5, "g3", answered=30000)]), f("third-address-group-without-a-pin", "linked", ["FEW_NETWORKS"], [c(1, "g1"), c(2, "g1"), c(3, "g2"), c(4, "g2", "card 2"), c(5, "g3", answered=30000, pin=False)]),
        case("second-source-ahead-of-a-confirmed-time", [27, 31], {"state": "joined", "reasons": []}, on=True, contacts=[c(1), c(2), c(3), c(4), c(5, source="card 2", answered=-900)], own_record=True, read_back=3, confirmed=86399),
        f("without-a-matching-pin", "linked", ["FEW_CONTACTS"], good[1:] + [c(1, pin=False)]), f("second-source-without-a-pin", "linked", ["SINGLE_SOURCE"], [c(i) for i in range(4)] + [c(5, source="card 2", pin=False)]),
        f("only-live-contact-proved-without-a-pin", "linked", ["FEW_CONTACTS"],
          [{**x, "answered": 1800} for x in good] + [c(5, pin=False)]),
        *(case(f"third-return-{age}-seconds-ago", [27], {"state": state, "reasons": reasons},
               on=True, contacts=good, own_record=True, returned={"a": 60, "b": 3500, "c": age})
          for age, state, reasons in ((86399, "joined", []), (86400, "linked", ["NOT_FINDABLE"]),
                                      (86401, "linked", ["NOT_FINDABLE"]))),
        *(case(f"return-ahead-of-a-time-confirmed-{age}-seconds-ago", [27, 31],
               {"state": state, "reasons": reasons}, on=True, contacts=good, own_record=True,
               returned={"a": -7200, "b": 10, "c": 15}, confirmed=age)
          for age, state, reasons in ((86399, "joined", []), (86400, "linked", ["NOT_FINDABLE"]))),
        f("read-back-from-two", "linked", ["NOT_FINDABLE"], good, back=2), f("no-record-of-its-own", "joined", [], good, own=False, back=0), f("everything-at-once", "linked", ["FEW_CONTACTS", "FEW_NETWORKS", "SINGLE_SOURCE", "NOT_FINDABLE"], [c(1)], back=0)])


def attempts():
    t = lambda address, at, expect=OK, **k: step("try-host", expect, address=address, at=at, **k)
    proved = step("proved", address="198.51.100.7")
    busy = lambda wait, **k: step("answers-busy", {"wait": wait}, address="198.51.100.7", **k)
    cases = [story("one-host", [28], [t("198.51.100.7", day(1)), t("198.51.100.7", day(1, 12, 9, 59), BUSY), t("198.51.100.7", day(1, 12, 10)), t("198.51.100.7", day(1, 13)), t("198.51.100.7", day(1, 20), BUSY), t("198.51.100.7", day(2, 11, 59, 59), BUSY), t("198.51.100.7", day(2, 12))]),
             story("another-host", [28], [t("198.51.100.7", day(1)), t("198.51.100.8", day(1)), t("2001:db8::7", day(1))]), story("the-same-host-in-another-form", [28], [t("198.51.100.7", day(1)), t("::ffff:198.51.100.7", day(1), BUSY), t("64:ff9b::c633:6407", day(1), BUSY)]),
             story("ipv6-counts-64-bits", [28], [t("2001:db8::7", day(1)), t("2001:db8::ffff:8", day(1), BUSY), t("2001:db8:0:1::7", day(1))]),
             story("host-inside", [28], [t("127.0.0.1", day(1), UNWANTED), t("::ffff:192.168.1.1", day(1), UNWANTED)]),
             story("busy-is-no-failed-attempt", [28], [x for n in range(5) for x in (t("198.51.100.7", day(1, 12, n)), busy([60, 60], retry_after_seconds=60))] + [t("198.51.100.7", day(1, 12, 5)), t("198.51.100.7", day(1, 12, 6), BUSY), t("198.51.100.7", day(1, 12, 15))],
                   "Nobody answers the sixth attempt, so the seventh has to wait 600 seconds"),
             story("busy-without-a-time", [28], [x for n, most in enumerate((30, 60, 120)) for x in (t("198.51.100.7", day(1, 12, n)), busy([0, most]))] + [t("198.51.100.7", day(1, 12, 3)), proved, t("198.51.100.7", day(1, 12, 4)), busy([0, 30])], "The limit is doubled each time, until the node answers"),
             story("only-failed-attempts-count", [28], [t("198.51.100.7", day(1)), proved, t("198.51.100.7", day(1, 12, 0, 1)), proved, t("198.51.100.7", day(1, 12, 0, 2)), t("198.51.100.7", day(1, 12, 0, 3), BUSY)], "Many nodes can live at one host. A victim that proves another identity than the one that was named has not proved"),
             story("an-address-from-a-person", [28], [t("198.51.100.7", day(1, 12, 0, n), given=day(1)) for n in (0, 20, 50, 59)] + [t("198.51.100.7", day(2, 11, 59, 59), given=day(1)), t("198.51.100.7", day(2, 12), given=day(1)), t("198.51.100.7", day(2, 12, 5), BUSY, given=day(1)), t("198.51.100.7", day(2, 12, 6), given=day(2, 12, 6))],
                   "For 24 hours only the wait between retries holds. After that the limits for other hosts begin, until the person asks again")]
    p = lambda path, node, at, expect=OK: t("198.51.100.7", at, expect, name=f"https://example.net/{path}", node=node)
    fails = lambda path, node: step("failed", address="198.51.100.7", name=f"https://example.net/{path}", node=node)
    proves = lambda path, node, at: step("proved", address="198.51.100.7", name=f"https://example.net/{path}", node=node, at=at)
    signs = lambda address, at, expect=OK: step("asks-signed", expect, address=address, at=at, name="https://example.net/a", node="x")
    many = lambda what, opened, count, at: step(what, {"opened": opened}, address="198.51.100.7", count=count, at=at)
    cases += [story("many-paths-behind-one-port-and-one-is-dead", [28], [p("dead", "x", day(1)), fails("dead", "x")] + [s for n in range(1, 6) for s in (p(n, f"n{n}", day(1, 12, 0, n)), proves(n, f"n{n}", day(1, 12, 0, n)))] + [p("dead", "x", day(1, 12, 9, 59), BUSY), p("dead", "x", day(1, 12, 10))],
                    "The dead one keeps nobody away from the others"),
              story("each-address-has-its-600-seconds", [28], [p("a", "x", day(1)), p("b", "y", day(1, 12, 0, 1)), p("a", "x", day(1, 12, 9, 59), BUSY), p("a", "x", day(1, 12, 10)), p("a", "x", day(1, 12, 20)), p("a", "x", day(1, 12, 30), BUSY), p("c", "z", day(1, 12, 30)), p("d", "w", day(1, 12, 30), BUSY)],
                    "Nobody answers, so each attempt has ended after 600 seconds. At 12:30 a had its 3 attempts, and with c the host has had 5"),
              story("a-host-without-a-node", [28], [many("many-fail", 5, 1000, day(1)), many("many-fail", 0, 1000, day(2, 11, 59, 59)), many("many-fail", 5, 1000, day(2))]),
              story("one-node-lives-at-the-host", [28], [many("many-prove", 1, 1, day(1)), many("many-fail", 8, 1000, day(1, 12, 1)), many("many-fail", 5, 1000, day(2, 12, 1))], "One proof allows 3 more. A day later it does not count any more"),
              story("one-node-at-two-addresses", [28], [p("a", "x", day(1)), proves("a", "x", day(1)), p("b", "x", day(1)), proves("b", "x", day(1)), many("many-fail", 8, 1000, day(1, 12, 1))], "Two proofs of one identity count once"),
              story("eight-nodes-live-at-the-host", [28], [many("many-prove", 8, 8, day(1)), many("many-fail", 29, 1000, day(1, 12, 1))]),
              story("the-33rd-failed-attempt", [28], [many("many-prove", 100, 100, day(1)), many("many-fail", 32, 32, day(1, 12, 1)), p("one-more", "x", day(1, 12, 2), BUSY)], "However many nodes were proved there"),
              story("four-open-at-once", [28], [p(x, x, day(1)) for x in "abcd"] + [p("e", "e", day(1), BUSY), fails("a", "a"), p("e", "e", day(1, 12, 0, 1)), p("f", "f", day(1, 12, 0, 2), BUSY), proves("b", "b", day(1, 12, 0, 3)), p("f", "f", day(1, 12, 0, 4))]),
              story("an-open-attempt-counts-like-a-failed-one", [28], [many("many-fail", 4, 4, day(1)), p("g", "g", day(1, 12, 1)), p("h", "h", day(1, 12, 1, 1), BUSY), proves("g", "g", day(1, 12, 1, 2)), p("h", "h", day(1, 12, 1, 3))], "g is the fifth until it is proved"),
              story("a-proof-ends-the-limit-only-for-this-node", [28], [p("a", "x", day(1)), proves("a", "x", day(1, 12, 0, 1)), p("a", "y", day(1, 12, 0, 2)), fails("a", "y"), p("a", "y", day(1, 12, 0, 3), BUSY), p("a", "x", day(1, 12, 0, 4)), p("b", "x", day(1, 12, 0, 5)), fails("b", "x"), p("b", "x", day(1, 12, 0, 6), BUSY)],
                    "x was proved at a. The limit goes on for y at the same address, and for x at another one"),
              story("a-second-proof-leaves-the-failure-of-another", [28], [p("a", "x", day(1)), proves("a", "x", day(1)), p("a", "y", day(1, 12, 0, 1)), fails("a", "y"), p("a", "x", day(1, 12, 0, 2)), proves("a", "x", day(1, 12, 0, 2)), p("a", "z", day(1, 12, 0, 3), BUSY)],
                    "Otherwise each new proof of x would allow one more attempt at an invented identity"),
              story("busy-of-one-node-leaves-the-failure-of-another", [28], [p("a", "x", day(1)), proves("a", "x", day(1)), p("a", "y", day(1, 12, 0, 1)), fails("a", "y"), p("a", "x", day(1, 12, 0, 2)), step("answers-busy", {"wait": [30, 30]}, address="198.51.100.7", retry_after_seconds=30, name="https://example.net/a", node="x"), p("a", "z", day(1, 12, 0, 3), BUSY)]),
              story("a-proved-node-that-is-off-does-not-count", [28], [p("a", "x", day(1)), proves("a", "x", day(1))] + [s for n in range(1, 5) for s in (p("a", "x", day(1, 12, n)), fails("a", "x"))] + [many("many-fail", 8, 1000, day(1, 12, 5))],
                    "Its row is the one for retries"),
              story("the-signed-question-belongs-to-the-attempt", [26, 28], [p("a", "x", day(1)), signs("198.51.100.7", day(1, 12, 0, 1)), fails("a", "x"), p("a", "y", day(1, 12, 9, 59), BUSY), many("many-fail", 4, 1000, day(1, 12, 10))],
                    "The answer to the signed question proves nobody. Both questions together are one failed attempt, so 4 of 5 are left"),
              story("a-node-without-a-pin-is-proved", [26, 28], [p("a", "x", day(1)), signs("198.51.100.7", day(1, 12, 0, 1)), proves("a", "x", day(1, 12, 0, 1)), many("many-fail", 8, 1000, day(1, 12, 1))]),
              story("the-signed-question-at-another-host", [26, 28], [p("a", "x", day(1)), signs("198.51.100.8", day(1, 12, 0, 1)), t("198.51.100.8", day(1, 12, 0, 2), BUSY, name="https://example.net/a", node="y")],
                    "The name leads somewhere else the second time. The question is the first attempt at this host, and counts there"),
              story("the-signed-question-at-another-host-that-was-tried", [26, 28], [t("198.51.100.8", day(1), name="https://example.net/a", node="y"), p("a", "x", day(1, 12, 5)), signs("198.51.100.8", day(1, 12, 5, 1), BUSY)])]
    cases += [case(f"wait-after-{n}-failures", [28], {"longest_wait": s}, failures=n) for n, s in ((1, 30), (2, 60), (7, 1920), (8, 3600), (50, 3600))]
    cases += [case(what, [28], {"tried": yes}, drawn_wait=1000, passed=passed, it_connects=connects) for what, yes, passed, connects in (("wait-is-not-over", False, 999, False), ("wait-is-over", True, 1000, False), ("a-connection-from-the-address-ends-the-wait", True, 5, True))]
    cases += [case(what, [28], {"tried": yes}, drawn_wait=1000, passed=5, it_connects=False, network_returned=True, live=live) for what, yes, live in (("the-return-of-the-network-ends-the-wait", True, 0), ("the-return-of-the-network-with-a-live-contact", False, 1))]
    cases += [case(what, [28], {"ends": end}, heard=heard, wait=wait, **more) for what, heard, wait, end, more in (("silent", [], 0, 10, {}), ("one-byte", [9], 0, 19, {}), ("byte-after-the-end", [5, 14, 25], 0, 24, {}), ("a-byte-every-nine-seconds", list(range(9, 900, 9)), 0, 600, {}),
              ("silent-while-the-question-waits", [], 50, 60, {}), ("an-error-ends-it-at-once", [1, 2], 0, 3, {"error": 3}), ("an-error-after-the-end", [1], 0, 11, {"error": 12}))]
    eight = lambda first, end: [[first, end]] * 8
    cases += [case(what, [28], {"begins": starts}, attempts=these) for what, these, starts in (
        ("silent-hosts-give-their-places-back", eight(None, 10) + eight(None, 10) + [[0, 1]], [0] * 8 + [1] * 8 + [2]), ("a-slow-host-keeps-its-place", eight(1, 30) + [[0, 1]], [0] * 8 + [30]), ("the-first-byte-comes-too-late", eight(2, 30) + [[0, 1]], [0] * 8 + [1]),
        ("an-error-frees-the-place", [[None, 0]] + eight(1, 30), [0] * 9), ("an-answer-frees-the-place", [[0, 1]] + eight(1, 30), [0] * 8 + [1]))]
    write("attempts", "Connections to hosts. Where name is missing, all steps mean the same name, port and path. In steps, try-host asks whether an attempt may begin, failed and proved tell how it ended, asks-signed is the question with sign true of MSH-026 that follows an answer, and many-prove and many-fail try count addresses with a node each, where opened is how many attempts may begin. tried tells whether the host is tried after passed seconds of drawn_wait, or when it_connects, or when network_returned is true, which is the node's own network, and live, the number of its live contacts, is 0. heard has the seconds in which bytes come that make no complete answer, wait is that of the question, error the second of an error, and ends the second in which the attempt ends. longest_wait is the limit in seconds for the random wait before a contact, or an address from a person, is tried again. "
          "attempts are waiting in this order, each with the second of its first byte or null, and with the second in which the other side has answered as a node or the attempt ends, both counted from its own beginning. begins has the second in which each one begins.", cases)


def clocks():
    s = lambda wall, forward, tell=False, sign=True, delete=True, **k: step("clocks", {"tell": tell, "sign": sign, "delete": delete}, wall=wall, forward=forward, **k)
    doubt = lambda wall, forward, **k: s(wall, forward, True, False, False, **k)
    asks = lambda expect, sign: step("question", expect, sign=sign)
    heard = lambda name, as_of, wall, forward: step("heard-from", name=name, as_of=as_of, wall=wall, forward=forward)
    f = lambda what, stored, *steps, note=None: story(what, [31], list(steps), note, stored=stored, wall=1000000, forward=50)
    write("clocks", "All times are in seconds. stored is the last stored instant or null at first start. wall and forward are the two readings at start. heard-from records a contact's answer. contacts supplies additional recent contact clocks now, others supplies clocks of other nodes that answered. For clocks return tell, sign and delete (warn the operator, may sign, may delete expired records). For question return as_of or error. Other steps return accepted.", [
        f("good", 999000, s(1000100, 150), s(1000400, 450)), f("earlier-than-the-last-instant", 1000401, doubt(1000100, 150), step("confirm-time"), s(1000200, 250)),
        f("contacts-agree-with-a-clock-that-went-back", 1000401, doubt(1000000, 50, contacts=[1000000] * 5), s(1000402, 452, contacts=[1000402]), note="The clock has to pass the stored instant first"),
        f("one-second-earlier", 1000001, s(1000000, 50, False, False), s(1000100, 150)), f("300-seconds-earlier", 1000300, s(1000000, 50, False, False), asks(BUSY, True), s(1000300, 350), asks({"as_of": 1000300}, True)),
        f("far-ahead-at-the-start", 900000, doubt(1000000, 50), asks(BUSY, True), asks({"as_of": 1000000}, False), doubt(1000010, 60, contacts=[900010, 1000010]), s(1000020, 70, contacts=[1000020])), f("far-ahead-and-set-right", 900000, doubt(1000000, 50), s(900120, 170, contacts=[900120]), note="The stored instant did not move while the clock was in doubt"), f("one-day-later", 913600, s(1000000, 50)),
        f("far-ahead-and-confirmed", 900000, doubt(1000000, 50), step("confirm-time"), s(1000010, 60)), f("most-contacts-do-not-agree-with-the-doubtful-clock", 900000, doubt(1000000, 50, contacts=[900000, 900000, 1000000])),
        f("jump-forward", 999000, doubt(1000301, 50), doubt(1000311, 60), step("confirm-time"), s(1000321, 70)),
        f("small-correction", 999000, s(1000300, 50)), f("jump-back", 999000, doubt(999000, 100)), f("a-small-step-back-while-it-runs", 999000, s(1000100, 150), s(1000000, 160, False, False), s(1000100, 260)),
        f("most-contacts-disagree", 999000, s(1000000, 50, True, True, False, contacts=[1000301, 1000500, 1000000])), f("half-of-the-contacts-disagree", 999000, s(1000000, 50, contacts=[1000301, 1000000])),
        f("first-start-with-a-wrong-clock", None, s(1000000, 50), s(1000010, 60, True, True, False, others=[1500010, 1500011, 1000010]), s(1000020, 70, True, True, False, others=[1500020]), s(1000030, 80, contacts=[1000030], others=[1500030, 1500031]),
          note="No node record of today is valid by this clock, so the node finds no contact. As soon as it has one, the others do not count"),
        f("others-agree-with-a-doubtful-clock", 900000, doubt(1000000, 50, others=[1000000, 1000000]), note="Only contacts end the doubt"),
        f("half-of-the-others-differ", None, s(1000000, 50, others=[1500000, 1000000])),
        f("start-again-in-doubt", 900000, s(1000000, 50, True, False, False), step("starts-again", wall=1000060, forward=5), s(1000060, 5, True, False, False)),
        f("a-contact-counts-for-24-hours", 999000, heard("a", 1000500, 1000100, 150), s(1086499, 86549, True, True, False), s(1086500, 86550)),
        f("each-contact-counts-once", 999000, *(heard("a", 1000500 + n, 1000100 + n, 150 + n) for n in range(3)), heard("b", 1000103, 1000103, 153), heard("c", 1000104, 1000104, 154), s(1000110, 160), note="Three of the five answers came from the contact with another time"),
        f("the-last-answer-of-a-contact-counts", 999000, heard("a", 1000500, 1000100, 150), heard("a", 1000110, 1000110, 160), s(1000120, 170)),
        f("an-answer-of-an-hour-ago-ends-the-doubt", 900000, heard("a", 1000010, 1000010, 60), s(1003610, 3660)), f("an-answer-from-before-the-start", 999000, heard("a", 1000500, 1000100, 150), step("starts-again", wall=1000110, forward=5), s(1000110, 5)),
        f("answers-from-before-a-sleep", 999000, heard("a", 1000100, 1000100, 150), heard("b", 1000100, 1000100, 150), doubt(1028910, 160), heard("c", 1028920, 1028920, 170), s(1028930, 180), note="The machine slept for 8 hours, and its first clock stood still. The answers of a and b do not count any more, so c ends the doubt"),
        f("short-sleeps-up-to-300-seconds", 999000, heard("a", 1000099, 1000100, 150), s(1000260, 160), s(1000420, 170, True, True, False), note="Two sleeps of 150 seconds. The clock of a is still carried on, now 301 seconds behind"),
        f("short-sleeps-of-301-seconds", 999000, heard("a", 1000099, 1000100, 150), s(1000260, 160), s(1000421, 170), note="The answer of a does not count any more"),
        f("contacts-differ-by-300", 999000, s(1000000, 50, contacts=[1000300, 999700])),
        f("small-steps-back-together-exceed-300", 1000000, s(999850, 51, sign=False), s(999700, 52, sign=False),
          doubt(999699, 53), doubt(1000000, 354, contacts=[1000000]), asks(BUSY, True), s(1000001, 355, contacts=[1000001])),
        f("one-second-back-after-300-seconds", 999000, s(1000060, 110), doubt(1000059, 410), asks(BUSY, True),
          asks({"as_of": 1000059}, False), doubt(1000061, 412), step("confirm-time"), s(1000062, 413)),
        f("one-second-back-after-299-seconds", 999000, s(1000060, 110), s(1000059, 409, sign=False), s(1000060, 410)),
        f("restart-301-seconds-behind", 999000, s(1000060, 110), step("starts-again", wall=999759, forward=50),
          doubt(999760, 51), asks(BUSY, True), s(1000061, 352, contacts=[1000061])),
        f("restart-sets-the-first-reading", 1000000, step("starts-again", wall=1000060, forward=0),
          s(1000059, 1, sign=False), s(1000060, 2)),
        f("confirmed-time-survives-a-restart", 900000, doubt(1000000, 50), step("confirm-time"),
          step("starts-again", wall=1000001, forward=0), s(1000002, 1)),
        f("contact-clock-counts-again", 999900, heard("a", 1000000, 1000000, 50), doubt(1000301, 50),
          s(1000001, 51), asks({"as_of": 1000001}, True))])


# 8 Lookup, publishing and repair
def lookups():
    n = lambda where, group, *near, **k: {"region": where, "group": group, "near": list(near), **k}
    cases = []

    def f(what, asked, end, covering, groups, others, revision, starts, network, bits=3, rules=(33, 34), note=None, **k):
        cases.append(case(what, rules, {"asked": asked, "end": end, "covering": covering, "groups": groups, "others": others, "revision": revision}, note, region="b5/8", reference_bits=bits, starts=starts, network=network, **k))
    ids = lambda *m: [f"f{i}" for i in m]
    fit = lambda count, **k: {f"f{i}": n("a/3", f"g{i}", **k.get(f"f{i}", {})) for i in range(2, count + 1)}
    start = lambda count, **k: n("a/3", "g1", *ids(*range(2, count + 1)), **{"revision": 4, **k})
    f("paths-take-turns", ["s1", "s2", "s3", "n2", "n3", "n1", "n4"], "nobody left", 2, 2, 5, 7, ["s1", "s2", "s3"], {
        "s1": n("0/1", "a", "n1", "n2"), "s2": n("c/2", "b", "n3"), "s3": n("a/3", "c", "n1", "n4", revision=5), "n1": n("9/4", "d"), "n2": n("a4/6", "e"), "n3": n("b/4", "f", revision=7), "n4": n("/0", "g")}, note="The first path takes n2, which shares 3 bits, before n1 with 2. The third path then takes n1")
    f("wide-claims-come-last", ["s", "h", "w1", "w2"], "nobody left", 2, 2, 2, 4, ["s"], {"s": n("a/3", "a", "w1", "w2", "h"), "w1": n("/0", "b", revision=1), "w2": n("/0", "c"), "h": n("a/3", "d", revision=4)}, bits=4)
    f("address-groups", ["s", "a1", "a2", "b1", "a3", "a4"], "nobody left", 6, 3, 0, 9, ["s"], {"s": n("a/3", "x", "a1", "a2", "a3", "a4", "b1"), **{f"a{i}": n("a/3", "a") for i in (1, 2, 3)}, "a4": n("a/3", "a", revision=9), "b1": n("a/3", "b")}, note="After two nodes of one group the others wait until no path has another node")
    f("ends-after-eight-answers", ["f1"] + ids(*range(2, 10)), "done", 9, 9, 0, 4, ["f1"], {"f1": start(16), **fit(16)})
    f("higher-revision-begins-again", ["f1"] + ids(*range(2, 14)), "done", 13, 13, 0, 6, ["f1"], {"f1": start(16), **fit(16, f5={"revision": 6})})
    f("same-revision-does-not", ["f1"] + ids(*range(2, 10)), "done", 9, 9, 0, 4, ["f1"], {"f1": start(16), **fit(16, f5={"revision": 4})})
    f("node-that-does-not-answer", ["f1"] + ids(*range(2, 11)), "done", 9, 9, 0, 4, ["f1"], {"f1": start(16), **fit(16, f3={"answers": False})})
    f("covers-is-false", ["f1"] + ids(*range(2, 11)), "done", 8, 8, 2, 4, ["f1"], {"f1": start(16), **fit(16, f2={"covers": False}, f3={"covers": False})})
    few = {"s": n("0/1", "z", "f1", *ids(*range(2, 11)), revision=4), "f1": n("a/3", "g1"), **{f"f{i}": n("a/3", f"g{(i + 1) // 2}") for i in range(2, 9)}, "f9": n("a/3", "g1"), "f10": n("a/3", "g5")}
    f("another-address-group-is-left", ["s", "f1"] + ids(*range(2, 9)) + ["f10"], "done", 9, 5, 1, 4, ["s"], few, note="After f8 there are eight answers, but f10 lies outside their four groups. f9 lies inside")
    f("fewest-taken", ["s", "p1", "q1", "p2", "q2", "p3", "q3"], "nobody left", 7, 7, 0, None, ["s"], {"s": n("a/3", "a", "p1", "p2", "p3"), "p1": n("a/3", "b", "q1", "q2", "q3"), **{x: n("a/3", x) for x in ("p2", "p3", "q1", "q2", "q3")}}, note="Among nodes of the highest level, the answer counts from which the fewest were taken")
    chain = {f"n{i}": n("0/1", f"g{i}", f"n{i + 1}") for i in range(69)}
    f("at-most-64", [f"n{i}" for i in range(64)], "64 asked", 0, 0, 64, None, ["n0"], {**chain, "n69": n("0/1", "g69")})
    again = lambda what, asked, end, covering, others, revision, network, note=None, **k: cases.append(case(what, [33, 34], {"asked": asked, "end": end, "covering": covering, "groups": covering, "others": others, "revision": revision}, note, region="b5/8", reference_bits=3, starts=[asked[0]], network=network, **k))
    again("silent-node-is-named-at-another-address", ["f1", "f3", "f2", "f3"], "nobody left", 3, 0, 9, {"f1": n("a/3", "g1", "f3", "f2", revision=4), "f2": n("a/3", "g2", "f3@b"), "f3": n("a/3", "g3", answers="b", revision=9)}, "f2 names f3 at the address b, and there it answers")
    again("silent-node-is-asked-only-once-more", ["f1", "f3", "f2", "f4", "f3", "f5"], "nobody left", 4, 0, 4, {"f1": n("a/3", "g1", "f3", "f2", "f4", "f5", revision=4), "f2": n("a/3", "g2", "f3"), "f3": n("a/3", "g3", answers=False), "f4": n("a/3", "g4", "f3@b"), "f5": n("a/3", "g5", "f3@c")}, "f2 names f3 at the same address, f4 at another one and f5 at a third")
    again("silent-node-counts-twice", ["n0", "x", "n1", "x"] + [f"n{i}" for i in range(2, 62)], "64 asked", 0, 63, None, {**chain, "n0": n("0/1", "g0", "x", "n1"), "n1": n("0/1", "g1", "x@b", "n2"), "n69": n("0/1", "g69"), "x": n("0/1", "x", answers="b")}, "x is asked twice, so 63 nodes use up the 64 questions")
    again("contact-at-its-proven-address", ["f1", "f2"], "nobody left", 2, 0, 9, {"f1": n("a/3", "g1", "f2", revision=4), "f2": n("a/3", "g2", answers="b", revision=9)}, "f2 is a contact, and f1 names it at an address where it does not answer", proven={"f2": "b"})
    others = [f"o{i}" for i in range(9)]
    home = {"f1": n("a/3", "h", *ids(*range(2, 11)), revision=4), **{f"f{i}": n("a/3", f"g{i}", reached="h") for i in range(2, 10)}}
    away = lambda what, more, end, groups, revision, f10, note: cases.append(case(what, [33, 34], {"asked": ids(*range(1, 10 + more)), "end": end, "covering": 9 + more, "groups": groups, "others": 0, "revision": revision}, note, region="b5/8", reference_bits=3, starts=["f1"], network={**home, "f10": f10}))
    away("one-address-group-named-as-nine", 1, "nobody left", 2, 5, n("a/3", "g10", revision=5), "Nine nodes are named in nine address groups and reached in one. f10 lies outside and has the newest revision")
    away("nobody-outside-the-group-that-was-reached", 0, "done", 1, 4, n("a/3", "h", revision=5), "f10 is named in the group in which the other nine were reached")
    cases.append(case("nodes-reached-in-one-group-count-together", [33], {"asked": ["s", "p1", "p2", "q", "p3"], "end": "nobody left", "covering": 5, "groups": 3, "others": 0, "revision": None}, "p1 and p2 were reached in the group h, so p3 waits until no path has another node", region="b5/8", reference_bits=3,
                      starts=["s"], network={"s": n("a/3", "a", "p1", "p2", "p3", "q"), "p1": n("a/3", "g1", reached="h"), "p2": n("a/3", "g2", reached="h"), "p3": n("a/3", "h"), "q": n("a/3", "z")}))
    away = {f"f{i}": {"leaves_out": True} for i in range(2, 9)}
    cases.append(case("refusing-nodes-do-not-end-it", [33, 34, 66], {"asked": ids(*range(1, 18)), "end": "done", "covering": 17, "groups": 17, "others": 0, "revision": 4, "leave_out": 8}, "The first eight fitting nodes leave the record out by choice. f9 has it, and the 8 answers after it bring no higher revision",
                      region="b5/8", reference_bits=3, starts=["f1"], network={"f1": start(17, revision=None, leaves_out=True), **fit(17, **away, f9={"revision": 4})}))
    cases.append(case("not-found-and-left-out", [34, 66], {"asked": ids(1, 2, 3), "end": "nobody left", "covering": 3, "groups": 3, "others": 0, "revision": None, "leave_out": 2}, region="b5/8", reference_bits=3, starts=["f1"],
                      network={"f1": start(3, revision=None, leaves_out=True), **fit(3, f3={"leaves_out": True})}))
    f("fewer-than-eight-fitting-nodes", ["f1", "f2", *others], "nobody left", 2, 2, 9, 4, ["f1"], {"f1": n("a/3", "g1", "f2", *others, revision=4), "f2": n("a/3", "g2"), **{x: n("c/2", x) for x in others}}, note="Nine answers after the record are not enough, because only two came from fitting nodes")
    f("not-found", ["f1"] + ids(2, 3), "nobody left", 3, 3, 0, None, ["f1"], {"f1": start(3, revision=None), **fit(3)})
    f("no-answer", ["f1", "f2"], "nobody left", 0, 0, 0, None, ["f1", "f2"], {"f1": n("a/3", "g1", answers=False), "f2": n("a/3", "g2", answers=False)})
    f("others-when-nobody-answered", [f"s{i}" for i in range(10)], "nobody left", 1, 1, 0, 4, [f"s{i}" for i in range(10)], {**{f"s{i}": n("a/3", f"g{i}", answers=False) for i in range(10)}, "s8": n("a/3", "g8", revision=4)}, note="After eight silent contacts the lookup goes on with the two that are left")
    f("others-twice-when-nobody-answered", [f"s{i}" for i in range(18)], "nobody left", 1, 1, 0, 4, [f"s{i}" for i in range(18)], {**{f"s{i}": n("a/3", f"g{i}", answers=False) for i in range(18)}, "s17": n("a/3", "g17", revision=4)})
    f("no-others-after-an-answer", [f"s{i}" for i in range(8)], "nobody left", 0, 0, 1, None, [f"s{i}" for i in range(9)], {**{f"s{i}": n("a/3", f"g{i}", answers=False) for i in range(9)}, "s3": n("c/2", "g3"), "s8": n("a/3", "g8", revision=4)})
    f("topic", ["f1"] + ids(*range(2, 9)), "done", 8, 8, 0, None, ["f1"], {"f1": start(16, revision=None, listings=3), **fit(16, f2={"listings": 1}, f3={"listings": 1})}, listings_wanted=5)
    f("topic-with-too-few-listings", ["f1"] + ids(*range(2, 11)), "nobody left", 10, 10, 0, None, ["f1"], {"f1": start(10, revision=None, listings=3), **fit(10)}, listings_wanted=5)
    f("topic-withdrawal-takes-one-away", ids(*range(1, 10)), "done", 9, 9, 0, None, ["f1"],
      {"f1": start(12, revision=None, listings=3),
       **fit(12, f2={"listings": 0}, f3={"listings": -1}, f8={"listings": 1}, f9={"listings": 1})},
      rules=(6, 7, 33, 34), listings_wanted=4,
      note="f2 repeats one of the three offers. f3 withdraws it. f8 brings a fourth slot, so only three are in use. f9 reopens the withdrawn slot")
    f("topic-unread-name", ids(*range(1, 11)), "nobody left", 10, 10, 0, None, ["f1"],
      {"f1": start(10, revision=None, listings=1), **fit(10, f8={"listings": 0})},
      rules=(22, 33, 34), listings_wanted=2,
      note="f8 lists a second name. No copy of that record could be verified. The lookup continues past eight answers")
    f("answers-from-any-node-count", ["f1", "o1", "f2", "o2", "f3", "o3", "f4", "o4", "f5", "o5", "f6", "o6", "f7", "o7", "f8", "o8", "f9", "o9", "f10", "f11", "f12"], "done", 12, 12, 9, 4, ["f1", "o1"],
      {**fit(16, f7={"revision": 4}), "f1": start(16, revision=None), "o1": n("c/2", "h1", *[f"o{i}" for i in range(2, 10)]), **{f"o{i}": n("c/2", f"h{i}") for i in range(2, 10)}}, note="f7 brings the record. The 8 answers after it are those of o7, f8, o8, f9, o9, f10, f11 and f12")
    f("ends-in-the-middle-of-a-round", ["f1", "h1", "f2", "h2", "f3", "h3", "f4", "h4", "f5"], "done", 9, 9, 0, 4, ["f1", "h1"], {**fit(16), "f1": start(16), "h1": n("a/3", "k1", *[f"h{i}" for i in range(2, 9)]), **{f"h{i}": n("a/3", f"k{i}") for i in range(2, 9)}})
    f("own-answer-states-another-region", ["f1"] + ids(*range(2, 10)), "done", 8, 8, 1, 4, ["f1"], {"f1": start(16), **fit(16, f2={"states": "0/1"})}, note="f2 was named with a region that it does not have, so it does not count among the 8")
    f("ninth-start-is-not-used", [f"s{i}" for i in range(8)], "nobody left", 8, 8, 0, None, [f"s{i}" for i in range(9)], {f"s{i}": n("a/3", f"g{i}") for i in range(9)})
    late = lambda *more, **k: {**{f"s{i}": n("c/2", f"s{i}", f"f{i}", f"g{i}") for i in range(1, 8)}, **{f"{x}{i}": n("a/3", f"{x}{i}", revision=4) for x in "fg" for i in range(1, 8)},
                               "s8": n("0/1", "s8", "m1"), **{f"m{i}": n("0/1", f"m{i}", f"m{i + 1}") for i in range(1, 4)}, "m4": n("0/1", "m4", *more), **k}
    paths, seven = [f"s{i}" for i in range(1, 9)], [f"s{i}" for i in range(1, 9)] + [f"f{i}" for i in range(1, 8)] + ["m1", "g1", "m2", "m3", "m4"]
    f("late-path-brings-a-higher-revision", seven + ["h"] + [f"g{i}" for i in range(2, 8)] + ["x1", "x2"], "done", 17, 17, 12, 5, paths, late("h", h=n("a/3", "h", *[f"x{i}" for i in range(1, 9)], revision=5), **{f"x{i}": n("a/3", f"x{i}", revision=5) for i in range(1, 9)}),
      rules=(33,), note="After g1 only the arrival of the eighth path is missing, so the other seven are left out. h brings a higher revision, and they go on")
    f("late-path-has-nobody-left", seven, "done", 8, 8, 12, 4, paths, late(), rules=(33,), note="m4 names nobody")
    f("late-path-never-arrives", seven + [f"q{i}" for i in range(1, 13)], "done", 8, 8, 24, 4, paths, late("q1", **{f"q{i}": n("0/1", f"q{i}", f"q{i + 1}") for i in range(1, 20)}, q20=n("0/1", "q20")), rules=(33,), note="With 32 nodes asked, the lookup no longer waits for the eighth path")
    f("only-the-asking-node-holds-it", [], "nobody left", 0, 0, 0, 3, [], {}, own_revision=3, note="It has no contact, asks nobody and finds the record")
    f("the-own-record-ends-no-lookup", ["f1"] + ids(*range(2, 17)), "nobody left", 16, 16, 0, 9, ["f1"], {"f1": start(16, revision=None), **fit(16)}, own_revision=9, note="No other node holds it. Without the own one the lookup takes the same way")
    f("the-own-record-is-newer", ["f1"] + ids(*range(2, 10)), "done", 9, 9, 0, 9, ["f1"], {"f1": start(16), **fit(16)}, own_revision=9)
    f("the-own-record-is-older", ["f1"] + ids(*range(2, 10)), "done", 9, 9, 0, 4, ["f1"], {"f1": start(16), **fit(16)}, own_revision=3)
    f("higher-revisions-below-the-own-one", ["f1"] + ids(*range(2, 14)), "done", 13, 13, 0, 9, ["f1"], {"f1": start(16), **fit(16, f5={"revision": 6})}, own_revision=9, note="f5 has a higher revision than f1, so 8 more answers follow, although the own one is higher still")
    write("lookups", "A network, and the nodes in the order in which the procedure asks them. A name in near can have an address after @, and without one it means the same address everywhere. answers is false or the only address at which a node answers. proven has the proven addresses of contacts. starts has the contacts with which the paths begin. reached is the address group in which a node was reached, when it is another one than the one named. A node has the region and address group that other nodes state for it, near in the order of its answer, and the revision of the record that it holds. states is the region that its own answer gives when that is another one. It answers with covers true when its region contains the key, unless the case says otherwise. own_revision is that of the record that the asking node holds itself, and revision that of the result, null for a topic. asked has the nodes in this order, and end is done, 64 asked or nobody left. For a topic, listings is the change in the number of usable listing slots after checking an answer. It can be negative and defaults to zero. listings_wanted is how many slots are enough. "
          "covering, groups and others are the numbers for the report of MSH-034. A node with leaves_out says that it refuses something under the key by choice, and leave_out is the number of these nodes, given when there is one.", cases)


def repairs():
    c = lambda i, where, group=None: {"region": where, "group": group or f"g{i}"}
    many = lambda count, where, first=0, group=None: [c(first + i, where, group) for i in range(count)]
    spread = many(8, "8/1", 100)  # enough address groups for the limit of 2
    f = lambda what, count, low, region, have, i=2, candidates=0, before=0, note=None, room=99999: case(what, [38], {"count": count, "low": low, "region": region}, note, own="68/5", neighbour=i, contacts=have, candidates=candidates, low=before, records=1000, room=room)
    cases = [f("twelve-are-enough", 12, 0, "68/5", spread + many(12, "48/5")), f("eleven-and-nobody-left", 11, 0, "4/2", spread + many(11, "48/5")), f("eleven-and-candidates-left", 11, 0, "68/5", spread + many(11, "48/5"), candidates=1),
             f("three-for-the-first-time", 3, 1, "68/5", spread + many(3, "48/5"), candidates=9), f("three-for-the-third-time", 3, 3, "4/2", spread + many(3, "48/5"), candidates=9, before=2, note="Invented candidates cannot hold up the repair"), f("four-end-the-count", 4, 0, "68/5", spread + many(4, "48/5"), candidates=9, before=2),
             f("one-address-group-counts-two", 11, 0, "4/2", spread + many(9, "48/5") + many(12, "4/3", 50, "h")), f("few-address-groups", 12, 0, "68/5", [c(i, "48/5", f"g{i % 5}") for i in range(12)]),
             f("whole-space-does-not-count", 0, 1, "4/2", spread + many(12, "/0")), f("nearest-neighbour", 12, 0, "68/5", spread + many(6, "60/5") + many(6, "6/3", 20), 4, note="6/3 contains the neighbour region 60/5 and fits"), f("two-bits-too-wide", 6, 0, "6/4", spread + many(6, "60/5") + many(6, "4/2", 20), 4),
             f("other-region", 0, 1, "/0", [c(i, "68/5") for i in range(20)], 0),
             f("the-store-is-just-large-enough", 11, 0, "4/2", spread + many(11, "48/5"), room=8000, note="3 bits less mean 8 times the records"), f("the-store-is-too-small", 11, 0, "68/5", spread + many(11, "48/5"), room=7999), f("the-store-is-too-small-for-a-thin-region", 3, 3, "68/5", spread + many(3, "48/5"), before=2, room=7999)]
    own = lambda what, region, have, note=None: cases.append(case(what, [38], {"region": region}, note, own="68/5", contacts=have))
    own("narrows-to-the-emptier-half", "6c/6", many(20, "68/6") + many(13, "6c/6", 30))
    own("32-are-not-enough", "68/5", many(20, "68/6") + many(12, "6c/6", 30))
    own("wide-claims-do-not-count", "68/5", many(20, "68/6") + many(12, "6c/6", 30) + many(40, "/0", 50), "Otherwise false claims could make every node leave a region")
    own("three-bits-wider-does-not-count", "68/5", many(20, "68/6") + many(12, "6c/6", 30) + many(5, "4/2", 60))
    own("other-regions-do-not-count", "68/5", many(20, "68/6") + many(12, "6c/6", 30) + many(40, "0a/8", 50))
    own("a-little-wider-counts", "68/6", many(16, "6c/6") + many(12, "68/6", 30) + many(5, "6/3", 60))
    r_ = lambda i, size, key, **more: {"id": f"r{i}", "size": size, "keys": [key], **more}
    foreign, mine = ([r_(i, 1000, key) for i in range(first, first + 9)] for first, key in ((1, "0a/8"), (11, "6b/8")))
    crowd = many(20, "68/6") + many(13, "6c/6", 30)
    cases.append(case("foreign-records-do-not-narrow", [38], {"region": "68/5"}, "9,000 bytes lie in the store and 8,000 are allowed, but no record has a key in 68/5", own="68/5", contacts=crowd, records=foreign, room=8000))
    cases.append(case("the-same-bytes-in-the-region-narrow", [38], {"region": "6c/6"}, own="68/5", contacts=crowd, records=mine, room=8000))
    cases.append(case("the-region-needs-just-what-is-allowed", [38], {"region": "68/5"}, own="68/5", contacts=crowd, records=mine[:8] + foreign, room=8000))
    cases.append({**f("foreign-records-do-not-count-for-the-doubling", 11, 0, "4/2", spread + many(11, "48/5"), room=8000, note="One record has a key in 68/5, and 8 times its size fits"), "records": mine[:1] + foreign})
    room = lambda what, leave, stops, *store, note=None: cases.append(case(what, [37, 38], {"leave": leave, "stops_copying": stops}, note, own="68/5", store=list(store), room=4000))
    room("a-foreign-record-goes-first", ["r3"], False, r_(1, 1000, "0a/8", mine=True), r_(2, 1000, "6b/8"), r_(3, 3000, "0a/8"), r_(4, 1000, "6c/8"), note="r1 is a record of the node itself")
    room("foreign-records-are-not-enough", ["r2", "r3"], True, r_(1, 5000, "6b/8"), r_(2, 1000, "0a/8"), r_(3, 1000, "0b/8"), note="It keeps r1 and tells the owner")
    room("a-foreign-record-stays-while-there-is-room", [], False, r_(1, 1000, "6b/8"), r_(2, 3000, "0a/8"))
    offered = lambda what, answer, leave, store, record, note=None: cases.append(case(what, [38], {"answer": answer, "leave": leave}, note, own="68/5", store=store, room=4000, offered_record=record))
    four = [r_(i, 1000, "0a/8") for i in range(1, 5)]
    offered("a-foreign-record-finds-a-full-store", "BUSY", [], four, r_(5, 1000, "0b/8"), "Otherwise somebody who offers one after the other empties the store of all of them")
    offered("a-record-of-the-region-finds-the-same-store", "kept", ["r1"], four, r_(5, 1000, "6b/8"))
    offered("a-newer-revision-of-a-foreign-record", "kept", [], four, r_(5, 1000, "0a/8", replaces="r2"), "It takes the place of r2, so a withdrawal reaches a full store too")
    offered("a-longer-revision-of-a-foreign-record", "kept", ["r1"], four, r_(5, 1500, "0a/8", replaces="r2"), "Other foreign records make room for it. Refused, the node would go on returning r2")
    offered("a-longer-revision-of-the-record-that-would-leave-first", "kept", ["r2"], four, r_(5, 1500, "0a/8", replaces="r1"), "r1 goes in any case and makes no room for the 500 bytes more")
    offered("a-longer-revision-in-the-region", "kept", ["r2"], [r_(1, 1000, "6b/8"), *four[1:]], r_(5, 1500, "6b/8", replaces="r1"))
    offered("a-foreign-record-that-just-fits", "kept", [], four[:3], r_(5, 1000, "0b/8"))
    offered("a-foreign-record-one-byte-too-large", "BUSY", [], four[:3], r_(5, 1001, "0b/8"))
    offered("a-record-of-the-region-and-no-foreign-one-is-left", "BUSY", [], [r_(i, 1000, "6b/8") for i in range(1, 5)], r_(5, 1000, "6c/8"))
    offered("a-record-of-the-region-fits-but-not-its-evidence", "BUSY", [], [r_(i, 1000, "6b/8") for i in range(1, 4)], r_(5, 1000, "6c/8", evidence=1), "Kept without its evidence, the node could not show who signed it")
    offered("a-record-of-the-region-just-fits-with-its-evidence", "kept", [], [r_(i, 1000, "6b/8") for i in range(1, 4)], r_(5, 600, "6c/8", evidence=400))
    offered("foreign-records-leave-for-the-evidence-too", "kept", ["r1", "r2"], four, r_(5, 1000, "6b/8", evidence=500))
    offered("a-foreign-record-fits-but-not-its-evidence", "BUSY", [], four[:3], r_(5, 1000, "0b/8", evidence=1))
    offered("a-newer-revision-brings-new-evidence", "kept", ["r1"], four, r_(5, 1000, "0a/8", replaces="r2", evidence=300), "The key that signed is another one now. This room is needed beside that of r2")
    thin = f("third-time-after-the-region-changed", 3, 3, "4/2", spread + many(3, "48/5"), candidates=9, before=2, note="The region had 5 bits at the first two checks of N(2)")
    cases.append({**thin, "own": "6/4"})
    cases.append(case("round-goes-on-when-the-region-changes", [38], {"checked": ["60/5", "7/4", "4/3", "0/2", "8/1", None]}, "Whoever begins again after each change never looks at 8/1", turns=["68/5", "6/4", "68/5", "6/4", "68/5", "6/4"]))
    later = lambda what, next_, **passed: cases.append(case(what, [38], {"next": next_}, own="68/5", passed={k[1:].replace("_", "/"): v for k, v in passed.items()}))
    wait = lambda what, next_, passed, waits, *soon, note=None: cases.append(case(what, [36, 38], {"next": next_}, note, own="68/5", passed={"60/5": passed}, waits={"60/5": waits}, soon=list(soon)))
    wait("neighbour-whose-wait-is-not-over", "7/4", 14399, 14400)
    wait("neighbour-whose-wait-is-over", "60/5", 14400, 14400)
    wait("neighbour-where-a-contact-lost-its-place", "60/5", 3600, 28800, "60/5")
    wait("neighbour-where-a-contact-lost-its-place-within-the-hour", "7/4", 3599, 28800, "60/5")
    later("neighbour-checked-half-an-hour-ago", "7/4", n60_5=1800)
    later("neighbour-checked-an-hour-ago", "60/5", n60_5=3600, n7_4=3599)
    later("every-neighbour-was-checked-in-this-hour", None, n60_5=3000, n7_4=2900, n4_3=2800, n0_2=2700, n8_1=2600)
    first = lambda what, region, known, *texts: cases.append(case(what, [38], {"region": region}, known=known, regions=list(texts), drawn=key("topic", "/ops/cryo")))
    first("new-node-with-31-known", "/0", 31, "68/5", "0/3")
    first("new-node-with-32-known", "0a/8", 32, "00/8", "100/9", "0/3")
    first("new-node-takes-the-lower-median", "0/3", 32, "00/8", "0/3")
    cases += [case(f"equal-halves-{half}", [38], {"region": region}, "Both halves have 20 nodes, so a draw decides", own="68/5", contacts=many(20, "68/6") + many(20, "6c/6", 30), drawn_half=half) for half, region in ((0, "68/6"), (1, "6c/6"))]
    have = [{"id": i, "region": region} for i, region in (("c1", "68/7"), ("c2", "0a/8"), ("c3", "/0"), ("c4", None), ("c5", "68/5"))]
    copy_ = lambda what, last, who, region: cases.append(case(what, [36], {"from": who, "region": region}, own="68/5", contacts=have, last=last))
    copy_("copies-from-a-contact-inside-the-own-region", None, "c1", "68/7")
    copy_("copies-from-a-wider-contact", "c1", "c3", "68/5")
    copy_("copies-from-the-first-again", "c5", "c1", "68/7")
    waiting = lambda what, who, region, **waits: cases.append(case(what, [36], {"from": who, "region": region}, own="68/5", contacts=[{**c, "wait": waits.get(c["id"], 0)} for c in have], last=None))
    waiting("copies-from-the-next-whose-wait-is-over", "c3", "68/5", c1=1)
    waiting("copies-from-nobody-while-all-wait", None, None, c1=1, c3=600, c5=28800)
    a = lambda i, group=None, region="a/3", returned=False, status="kept": {"id": f"n{i}", "region": region, "group": group or f"g{i}", "returned": returned, "status": status}
    ids = lambda *n: [f"n{i}" for i in n]
    offer = lambda what, offered, copies_, nodes, note=None: cases.append(case(what, [35], {"offered": offered, "known_copies": copies_}, note, key="b5/8", reference_bits=4, answered=nodes))
    offer("eight-copies", ids(*range(1, 9)), 8, [a(i) for i in range(1, 11)])
    offer("one-of-the-first-eight-did-not-return-it", ids(3), 11, [a(i, returned=i not in (3, 10)) for i in range(1, 13)], "10 copies were counted before. The first 8 covering nodes get the record nevertheless, and n10 comes too late")
    offer("another-one-in-place-of-a-refusal", ids(*range(1, 10)), 8, [a(i, status="refused" if i == 2 else "known") for i in range(1, 12)])
    offer("eight-copies-in-three-address-groups", ids(*range(1, 9), 10), 9, [a(i, "g%d" % (i % 3)) for i in range(1, 10)] + [a(10, "h1"), a(11, "h2")], "After eight copies only further address groups count, until there are four")
    before = lambda i, seconds, group=None: {**a(i, group), "kept_before": seconds}
    back = lambda *n: [a(i, returned=True) for i in n]
    offer("a-node-that-does-not-return-it-is-passed-over", ids(9), 8, back(1, 2) + [before(3, 86399)] + back(4, 5, 6, 7, 8) + [a(9), a(10)], "n3 answered kept a day ago less one second. 7 nodes returned the record, and n9 is the eighth copy")
    offer("passed-over-for-24-hours", ids(3, 9), 8, back(1, 2) + [before(3, 86400)] + back(4, 5, 6, 7, 8) + [a(9), a(10)], "n3 gets it again, but counts only when it returns it")
    offer("three-returned-it-so-all-get-it-again", ids(*range(4, 11)), 8, back(1, 2, 3) + [before(4, 900), before(5, 900)] + [a(i) for i in range(6, 12)], "n4 and n5 do not count, so n6 to n10 are the other 5 copies")
    offer("four-returned-it-so-nobody-gets-it-again", ids(*range(6, 10)), 8, back(1, 2, 3, 4) + [before(5, 900)] + [a(i) for i in range(6, 11)])
    offer("passed-over-does-not-count-for-the-address-groups", ids(10), 9, [a(i, "g%d" % (i % 3), returned=True) for i in range(1, 9)] + [before(9, 900, "h1"), a(10, "h2"), a(11, "h3")], "n10 brings the fourth group")
    offer("passed-over-behind-the-eighth-copy", [], 8, back(*range(1, 9)) + [before(9, 90000)], "It has no turn, although 24 hours are over")
    refused_ = lambda i, seconds: {**a(i), "refused_before": seconds}
    offer("a-node-that-refused-gets-it-only-after-a-day", ids(1, *range(3, 10)), 8, [a(1), refused_(2, 86399)] + [a(i) for i in range(3, 12)], "n2 answered NOT_WANTED a day ago less one second. That only few nodes have the record changes nothing")
    offer("a-refusal-of-yesterday-may-have-ended", ids(*range(1, 9)), 8, [a(1), refused_(2, 86400)] + [a(i) for i in range(3, 12)])
    offer("one-of-eight-refuses-so-another-one-gets-it", ids(*range(1, 10)), 8, [a(i, "g%d" % (i % 4)) for i in range(1, 8)] + [a(8, status=BUSY), a(9, "h1", "c/2")], "8 of the nodes that answered cover the key, but only 7 keep the record")
    r = lambda i, size, **copies_: {"id": f"r{i}", "size": size, "copies": {k[1:] + "/8": n for k, n in copies_.items()}}
    packed = lambda what, offered, copies_, own, receiver="/0", refuses=(), note=None, left=262144, **more: cases.append(case(what, [21, 35, 36], {"offered": [f"r{i}" for i in offered], "copies": {f"{k:02x}/8": n for k, n in copies_.items()}}, note, own_records=own, receiver=receiver, refuses=list(refuses), left=left, **more))
    packed("an-offer-leaves-out-what-the-node-was-passed-over-for", [1], {0xb5: 1, 0x0a: 2}, [r(1, 900, kb5=0), r(2, 800, k0a=2)], note="The node said a while ago that it kept r2, and did not return it", passed_over=["r2"])
    packed("a-copy-counts-only-for-the-keys-that-the-receiver-covers", [1, 2], {0xb5: 1, 0xb1: 1, 0x0a: 2}, [r(1, 900, kb5=0), r(2, 800, kb1=0, k0a=2)], receiver="b/4", note="Nobody looks for a record with the key 0a/8 at this node")
    packed("a-receiver-that-does-not-cover-the-key-of-the-lookup", [1, 2], {0xb5: 1, 0x0a: 0, 0xc3: 1, 0xc4: 1}, [r(1, 900, k0a=0, kb5=0, kc3=0), r(2, 800, kc4=0)], receiver="c/2", key="b5/8", note="Too few nodes cover b5/8, so the record goes to this one, and it is a copy for this key")
    packed("an-offer-has-the-other-own-records-too", [1, 2, 3], {0xb5: 2, 0x0a: 1, 0x0b: 1, 0xc3: 3}, [r(1, 900, kb5=1), r(2, 800, k0a=0, k0b=0), r(3, 800, kc3=3)], refuses=["r3"], note="The node keeps r1 and r2, so each of their keys has one more known copy. It refuses r3")
    packed("only-records-that-the-receiver-may-list", [1, 3], {0xb5: 1, 0x0a: 0, 0xb1: 1}, [r(1, 900, kb5=0), r(2, 800, k0a=0), r(3, 800, kb1=0)], receiver="b/4", note="The region of the node does not cover the key of r2")
    packed("sixteen-records-in-one-offer", range(1, 17), {i: int(i < 17) for i in range(1, 18)}, [r(i, 900, **{f"k{i:02x}": 0}) for i in range(1, 18)])
    packed("too-many-bytes-for-one-action", [1, 2], {1: 1, 2: 1, 3: 0}, [r(1, 20000, k01=0), r(2, 40000, k02=0), r(3, 1, k03=0)], left=60000, note="The lookup has used the rest of the 65,536 bytes")
    packed("the-record-that-is-published-always-goes", [1], {1: 1, 2: 0}, [r(1, 90000, k01=0), r(2, 1, k02=0)], left=60000)
    offer("higher-levels-first", ids(3, 4, 1, 2), 4, [a(1, region="/0"), a(2, region="c/2"), a(3), a(4)], "n1 covers the key with a wide claim, so it comes after n3 and n4. n2 does not cover it")
    offer("others-only-until-there-are-eight", ids(*range(2, 9), 1), 8, [a(1, region="c/2")] + [a(i) for i in range(2, 9)] + [a(9, region="c/2")])
    offer("others-get-nothing-when-eight-cover-the-key", ids(*range(1, 9)), 8, [a(i, "g%d" % (i % 3)) for i in range(1, 9)] + [a(9, "h1", "c/2")])
    write("repairs", "The neighbour i of the own region is checked, or the own region is narrowed, or a new node chooses its region, or a node chooses from which contact and in which region it copies after the one in last, or it publishes a record or reads it back. records is the space of the records with a key in the region, or has all records of the store with their sizes and keys, and room is the space that the operator allows. drawn_half is 0 or 1 at random. "
          "from is the contact from which it copies, or null. count is the number of contacts counted in the neighbour region. store has all records of a node that makes room, the one that came first at the beginning, leave has those that go, mine marks its own, and stops_copying tells whether it stops. offered_record is a record that another node offers to it, replaces the earlier revision of the same slot in the store, evidence the size of its evidence that the node does not hold yet, and answer what it gets, kept or BUSY. wait is the number of seconds until the wait of a contact is over, and 0 when it is missing. "
          "answered has the nodes that answered the lookup of key, in this order: whether each returned the record, and its status after an offer. kept_before tells how many seconds ago the node last offered it this revision, when it answered kept or known then, and refused_before the same when it answered NOT_WANTED. offered has those that get an offer, in this order, and known_copies the copies that the node knows afterwards. own_records has the own records in the order in which the node takes them into one offer, first the one that it publishes, each with its size and the known copies of its keys. left is what MSH-036 still allows in this action. The node with the region receiver does not keep those in refuses, is passed over for those in passed_over, key is the key that was looked up, without it the only one of the first record, and copies has the known copies afterwards. candidates is the number of nodes in the neighbour region that are left to try, low how many checks in a row counted fewer than 4, before and after this one, and region the own region afterwards. drawn is a random key. passed tells how many seconds ago a neighbour region was checked, waits has its present wait, 3,600 when it is missing, soon has those whose count was below 4 or where a contact lost its place since then, and next is the one that has its turn, or null. turns has the own region at each turn of one round, and checked the neighbour regions that have their turn, null at the end of the round.", cases)


def restarts():
    ask = lambda at, *answers: step("covers", {"covers": [yes for _, yes in answers]}, regions=[text for text, _ in answers], at=at)
    hours = 3600
    live = lambda begin, end: step("contact-until", begin=begin, end=end)
    back = 25 * hours
    after_silence = [
        step("copied-from", region="68/5", node="x", more=True, at=back),
        live(back + 900, back + 24 * hours),
        ask(back + 24 * hours, ("68/5", False)),
        step("copied-from", region="68/5", node="x", more=False, at=back + 24 * hours + 900),
        ask(back + 24 * hours + 900, ("68/5", True))]
    write("restarts", "What a node may answer with covers true. Each story begins at the first step, which can be at any second. The store starts complete unless the story says otherwise. Only answers in the story count.", [
        story("ordinary-restart", [37], [ask(0, ("68/5", True), ("680/9", True), ("6/4", False), ("/0", False))], own="68/5"),
        story("first-start", [37], [step("started-new", at=0), ask(0, ("68/5", False)), live(900, 24 * hours), ask(24 * hours, ("68/5", False)), live(24 * hours + 900, 24 * hours + 900), ask(24 * hours + 900, ("68/5", True))], "The first contact answered after 900 seconds, and 24 hours count from there", own="68/5"),
        story("no-answer-for-1799-seconds", [27, 37], [step("started-new", at=0), live(0, 900), live(2699, 2699), live(3600, 24 * hours), ask(24 * hours, ("68/5", True))], own="68/5"),
        story("no-answer-for-30-minutes", [27, 37], [step("started-new", at=0), live(0, 900), live(2700, 24 * hours), ask(24 * hours, ("68/5", False)), live(24 * hours + 900, 24 * hours + 2700), ask(24 * hours + 2700, ("68/5", True))], "The contact was not live for an instant, so the 24 hours begin again", own="68/5"),
        story("copies-do-not-end-it", [37], [step("started-new", at=0), live(0, 900), step("copied-from", region="68/5", node="x", more=False, at=900), step("copied-from", region="6/3", node="y", more=False, at=900), ask(900, ("68/5", False)), live(1800, 24 * hours), ask(24 * hours, ("68/5", True))], "Two hostile nodes could otherwise end it at once with empty copies", own="68/5"),
        story("copying-has-not-finished", [37], [step("started-new", at=0), live(0, 900), step("copied-from", region="68/5", node="x", more=True, at=900), live(1800, 30 * hours), ask(30 * hours, ("68/5", False)), step("copied-from", region="68/5", node="x", more=False, at=30 * hours), ask(30 * hours, ("68/5", True))],
              "Over a slow link 24 hours are not enough to copy a large region", own="68/5"),
        story("one-finished-copy-is-enough", [37], [step("started-new", at=0), live(0, 900), step("copied-from", region="68/5", node="x", more=True, at=900), step("copied-from", region="68/5", node="y", more=False, at=1800), step("copied-from", region="68/5", node="x", more=True, at=2700), live(3600, 24 * hours), ask(24 * hours, ("68/5", True))], own="68/5"),
        story("nobody-has-the-whole-part", [37], [step("started-new", at=0), live(0, 900), step("copied-from", region="68/5", node="x", covers=False, more=True, at=900), step("copied-from", region="680/9", node="y", more=True, at=1800), live(2700, 24 * hours), ask(24 * hours, ("68/5", True))],
              "x does not hold the region completely, and y has only a part of it. So the 24 hours decide", own="68/5"),
        story("the-contact-with-the-whole-part-is-gone", [37], [step("started-new", at=0), live(0, 900), step("copied-from", region="68/5", node="x", more=True, at=900), live(1800, 24 * hours), ask(24 * hours, ("68/5", False)), step("contact-is-gone", node="x"), live(24 * hours + 900, 24 * hours + 900), ask(24 * hours + 900, ("68/5", True))], own="68/5"),
        story("region-grows", [37, 38], [live(0, 0), step("widened", region="6/3", at=0), ask(0, ("68/5", True), ("60/5", False), ("7/4", False), ("6/3", False), ("8/1", False)), live(900, 24 * hours - 900), ask(24 * hours - 900, ("68/5", True), ("60/5", False)), live(24 * hours, 24 * hours), ask(24 * hours, ("60/5", True), ("6/3", True))], own="68/5"),
        story("full-store", [37], [live(0, 0), step("store-full", at=0), ask(0, ("68/5", False)), live(900, 30 * hours), ask(30 * hours, ("68/5", False)), step("store-has-room", at=30 * hours), live(30 * hours + 900, 54 * hours - 900), ask(54 * hours - 900, ("68/5", False)), live(54 * hours, 54 * hours), ask(54 * hours, ("68/5", True))], own="68/5"),
        story("old-copy-of-the-store", [37], [step("started-from-old-copy", at=0), ask(0, ("68/5", False))], own="68/5"),
        story("alone-for-a-day", [37], [live(0, 900), ask(24 * hours + 900, ("68/5", True)), ask(24 * hours + 901, ("68/5", False)), live(25 * hours, 25 * hours), ask(25 * hours, ("68/5", False)), live(25 * hours + 900, 49 * hours), ask(49 * hours, ("68/5", True))], own="68/5"),
        story("contacts-with-a-gap", [37], [step("started-new", at=0), live(0, 20 * hours), live(21 * hours, 40 * hours), ask(40 * hours, ("68/5", False)), live(40 * hours + 900, 45 * hours), ask(45 * hours, ("68/5", True))], "The 24 hours begin again after a gap of more than 30 minutes", own="68/5"),
        story("own-record-is-newer", [64], [step("own-record-seen", {"tell": False, "sign": True}, revision="1797940800", remembered="1797940800", at=0), ask(0, ("68/5", True)), step("own-record-seen", {"tell": True, "sign": False}, revision="1797940801", remembered="1797940800", at=0), ask(0, ("68/5", False))], own="68/5"),
        story("each-widening-has-its-own-day", [37, 38], [
            step("started-new", at=0), live(0, 6 * hours),
            step("widened", region="6/4", at=6 * hours), live(6 * hours + 900, 12 * hours),
            step("widened", region="6/3", at=12 * hours), live(12 * hours + 900, 24 * hours),
            ask(24 * hours, ("68/5", True), ("60/5", False), ("7/4", False), ("6/4", False)),
            live(24 * hours + 900, 30 * hours),
            ask(30 * hours, ("6/4", True), ("7/4", False), ("6/3", False)),
            live(30 * hours + 900, 36 * hours), ask(36 * hours, ("6/3", True))], own="68/5"),
        story("widening-during-a-copy", [37, 38], [
            step("started-new", at=0), live(0, 900),
            step("copied-from", region="68/5", node="x", more=True, at=1800),
            live(2700, 12 * hours), step("widened", region="6/4", at=12 * hours),
            live(12 * hours + 900, 36 * hours),
            ask(36 * hours, ("68/5", False), ("60/5", True), ("6/4", False)),
            step("copied-from", region="68/5", node="x", more=False, at=36 * hours + 900),
            ask(36 * hours + 900, ("6/4", True))], own="68/5"),
        story("widening-keeps-a-finished-copy", [37, 38], [
            step("started-new", at=0), live(0, 900),
            step("copied-from", region="68/5", node="x", more=False, at=1800),
            live(2700, 12 * hours), step("widened", region="6/4", at=12 * hours),
            step("copied-from", region="68/5", node="y", more=True, at=12 * hours + 900),
            live(12 * hours + 1800, 24 * hours),
            ask(24 * hours, ("68/5", True), ("60/5", False), ("6/4", False)),
            live(24 * hours + 900, 36 * hours), ask(36 * hours, ("6/4", True))], own="68/5"),
        story("a-source-at-the-end-of-the-wait", [37], [
            step("started-new", at=0), live(0, 24 * hours - 900),
            step("copied-from", region="68/5", node="x", more=True, at=24 * hours),
            ask(24 * hours, ("68/5", False)),
            step("copied-from", region="68/5", node="x", more=False, at=24 * hours + 900),
            ask(24 * hours + 900, ("68/5", True))], own="68/5"),
        story("first-source-after-a-day-alone", [37], [live(0, 0), *after_silence],
              "The first reply after 25 hours of silence comes from x. It stays live but the copy takes over a day.", own="68/5"),
        story("a-question-before-the-first-source", [37], [live(0, 0), ask(back, ("68/5", False)), *after_silence],
              "The same history with a question just before x answers. Asking cannot change the outcome.", own="68/5"),
        story("wider-before-the-first-answer", [37, 38], [
            step("widened", region="6/4", at=back),
            ask(back, ("68/5", True), ("60/5", False)),
            live(back + 900, back + 24 * hours),
            ask(back + 24 * hours, ("68/5", True), ("60/5", False)),
            live(back + 24 * hours + 900, back + 24 * hours + 900),
            ask(back + 24 * hours + 900, ("6/4", True))],
              "The first reply comes 15 minutes after the change. The original part stays complete.", own="68/5"),
        story("the-store-fills-during-a-copy", [37, 38], [
            step("started-new", at=0), live(0, 0),
            step("copied-from", region="68/5", node="x", more=True, at=900),
            step("widened", region="6/4", at=1800), live(1800, 1800),
            step("store-full", at=2700), live(2700, hours), step("store-has-room", at=hours),
            live(hours + 900, 24 * hours), ask(24 * hours, ("68/5", False), ("60/5", False)),
            live(24 * hours + 900, 25 * hours), ask(25 * hours, ("6/4", True))],
              "The new wait is for the whole region. Nobody offers it after the stop.", own="68/5"),
        story("the-backup-lacks-a-finished-copy", [37], [
            step("started-new", at=0), live(0, 0),
            step("copied-from", region="68/5", node="x", more=False, at=900),
            step("started-from-old-copy", at=1800), live(1800, 1800),
            step("copied-from", region="68/5", node="y", more=True, at=2700),
            live(3600, 25 * hours), ask(25 * hours, ("68/5", False)),
            step("copied-from", region="68/5", node="y", more=False, at=25 * hours + 900),
            ask(25 * hours + 900, ("68/5", True))], own="68/5"),
        story("a-newer-own-record-during-a-copy", [37, 64], [
            step("started-new", at=0), live(0, 0),
            step("copied-from", region="68/5", node="x", more=True, at=900),
            live(1800, hours),
            step("own-record-seen", {"tell": True, "sign": False}, revision="2", remembered="1", at=hours),
            live(hours + 900, 24 * hours), ask(24 * hours, ("68/5", False)),
            live(24 * hours + 900, 25 * hours), ask(25 * hours, ("68/5", True))],
              "The day begins on seeing the record. No copy is offered during that day.", own="68/5"),
        story("a-copy-of-only-half", [37], [
            step("started-new", at=0), live(0, 0),
            step("copied-from", region="68/5", node="x", more=True, at=900),
            step("copied-from", region="68/6", node="y", more=False, at=1800),
            live(2700, 24 * hours),
            ask(24 * hours, ("68/6", False), ("6c/6", False), ("68/5", False)),
            step("copied-from", region="68/5", node="x", more=False, at=24 * hours + 900),
            ask(24 * hours + 900, ("68/5", True))],
              "The copy from y does not divide the waiting part. The offer from x is still open.", own="68/5"),
        story("two-parts-added-at-once", [32, 37, 38], [
            step("widened", region="6/3", at=0),
            step("copied-from", region="6/3", node="x", more=True, at=0),
            step("copied-from", region="60/5", node="y", more=False, at=900),
            live(1800, 24 * hours),
            ask(24 * hours, ("68/5", True), ("60/5", True), ("7/4", False), ("6/3", False)),
            step("copied-from", region="6/3", node="x", more=False, at=24 * hours + 900),
            ask(24 * hours + 900, ("6/3", True))],
              "The new parts are two neighbour regions. One of them is copied in full from y.", own="68/5"),
        story("the-operator-has-not-confirmed", [37, 64], [
            step("own-record-seen", {"tell": True, "sign": False}, revision="2", remembered="1", at=0),
            live(0, 12 * hours),
            step("own-record-seen", {"tell": True, "sign": False}, revision="2", remembered="1", at=12 * hours),
            live(12 * hours + 900, 24 * hours), ask(24 * hours, ("68/5", True)),
            step("own-record-seen", {"tell": False, "sign": False}, revision="1", remembered="1", at=24 * hours)],
              "Seeing the same revision again does not restart the day. Neither the passing day nor the older record permits signing.", own="68/5")])


def timers():
    f = lambda what, tasks, last, work, live, turns, new=False: case(what, [36], {"tasks": tasks}, last=last, work=work, live=live, turns=turns, new=new)
    w = lambda what, live, moved, low, high, new=False: case(what, [36], {"wait": [low, high]}, live=live, moved=moved, new=new)
    n = lambda what, yes, actions, live, *copies_, before=(), **k: case(what, [36], {"new": yes}, actions=actions, **k, live=live, copies={f"key {i}": k for i, k in enumerate(copies_)}, before_the_start=list(before))
    t = lambda what, after, passed, withdrawn=False: case(what, [35], {"after": after}, passed=passed, withdrawn=withdrawn)
    fast, rare, hour = "fewest copies", "candidate", 3600
    row = lambda what, rules, hours, note=None, **given: case(what, rules, {"waits": [int(x * hour) for x in hours]}, note, **given)
    c = lambda i, heard, region="68/5", **k: {"id": f"c{i}", "heard": heard, "region": region, **k}
    asks = lambda what, who, region, *contacts, own="68/5", note=None, **more: case(what, [36], {"asked": who, "region": region}, note, own=own, asks_one_of=list(contacts), **more)
    due = lambda what, yes, known, then, now, last=None, note=None: case(what, [35], {"due": yes}, note, known_copies=known, contacts_then=list(then), contacts_now=list(now), last_time=last)
    starts = lambda what, yes, actions, live, *copies_, before=(), note=None: case(what, [36], {"at_once": yes}, note, first_contact=True, actions=actions, live=live, copies={f"key {i}": k for i, k in enumerate(copies_)}, before_the_start=list(before))
    twelve = [5 * i for i in range(1, 13)]
    met = lambda i, region="/0": {"id": i, "region": region, "status": "kept"}
    found = lambda i, returned=False, region="/0": {"id": i, "region": region, "returned": returned, "status": "kept"}
    first = lambda what, before, after, contacts_, answered, rules=(35, 36), note=None, first=True, **more: case(what, rules, {"before_the_lookup": before, "after_the_lookup": after}, note, first_turn=first, key="b5/8", met=contacts_, found_by_lookup=answered, **more)
    write("timers", "last is the number of the last task, work has the tasks that have work, live is the number of live contacts, and new tells whether the node is new, with new_for only during so many actions. candidate stands for the action that tries one, and fewest copies for the one that publishes the key with the fewest known copies and refusals together. tasks has what the actions do, in this order, null for nothing. wait is the shortest and longest wait in seconds after an action that moved so many bytes. "
          "actions is how many the node began with a live contact since its start, copies has the known copies for each of its keys, and before_the_start tells for each such action in an earlier life how many seconds before this start that was. ran_last tells how many seconds before this start the node stored an instant last, or null at its first start, and only_by_timer whether it waits for timer turns to prove remembered contacts and publish unchanged records. keys has the keys that task 1 takes at the seconds in turns_at: waiting are those not published since a change, and due has the second in which each other one is read back next. waits has the seconds from the publication of a key to the first reading, and from each reading to the next. leaves: the node publishes its withdrawals and then stops. after is the wait in seconds before a change may start its own action. passed counts from the last such start for this slot, including a withdrawal and time across a restart. A timer turn can publish sooner. returned has the number of nodes that returned the record at each reading since the publication, brought what came at each turn with one contact, checks for each check of a neighbour region how many contacts there were gone and the count, and waits then has the seconds until the first turn and after each one. "
          "For brought, new and nothing are completed copies, more leaves a page to follow and interrupted means no reply or BUSY. The copy waits exclude the retry delay of MSH-028. "
          "asks_one_of has the contacts with the seconds since their last answer, and, for one that failed, retry has the seconds until its wait is over. unanswered has the questions since its last answer. asked is the one that task 6 asks, or with alone the action of a node without a live contact, and region the region in the question, null when it asks only for near. tried is whom task 6 tries, candidate, former contact or null, and last_one says how many seconds ago it tried a former contact. "
          "due tells whether a key is due before its time: contacts_then are the contacts at its last lookup, and last_time tells how many seconds ago it was looked up for this reason, or is null. publishes is the key that a new node takes, when each has these known copies and refusals. before_the_card is how many of the actions the node had begun when a person last gave it a card. "
          "at_once tells whether the turn after the first contact since the start comes at once and publishes, and first that this is so. done is the number of actions with fewer than 4 live contacts before these. signs_next has the seconds after issued_at between which a record that lasts for life seconds gets its next revision. since is the number of copying actions after the last one that asked for notices, and others_wait tells whether other records wait to be copied. "
          "delegation is the number of seconds after issued_at at which the delegation ends that signed the record. "
          "met has the live contacts of a node that publishes a record at the key, with the region that it knows of each one, null when it knows none, and the status that each one gives to an offer. first_turn tells whether this is the turn that comes at once after the first contact since a start. found_by_lookup has the nodes that answered the lookup, in this order: whether each returned the record, and its status after an offer. "
          "before_the_lookup has those that get an offer before it, in any order, and after_the_lookup those that get one after it, in this order. With chooses true, the key is the id key of the node, and it chooses its region after this lookup. It then signs the next revision of its node record, and after_the_lookup has those that get that one.", [
        f("in-turn", [3, 6, 1, 2, 3], 2, [1, 2, 3, 6], 4, 5), f("one-task", [5, 5], 5, [5], 9, 2), f("nothing-to-do", [None], 1, [], 9, 1), f("three-contacts", [rare, 3, rare, 6, rare, 1], 2, [1, 2, 3, 6], 3, 6), f("alone-with-one", [rare, 1, rare, 2], 6, [1, 2], 1, 4),
        f("new-with-three-contacts", [rare, fast, rare, fast], 2, [1, 2, 3, 6], 3, 4, True), f("new-with-four-contacts", [fast, fast, fast], 2, [1, 2, 3, 6], 4, 3, True),
        {**f("a-task-keeps-its-turn-while-the-node-is-new", [fast, fast, 3, 6, 1], 2, [1, 2, 3, 6], 4, 5, True), "new_for": 2, "note": "The node is new only during the first two actions"},
        w("ordinary", 4, 262144, 30, 90), w("little-moved", 4, 100, 30, 90), w("twice-the-limit", 4, 524288, 60, 180), w("few-contacts", 3, 65536, 5, 15), w("whole-object-with-few-contacts", 3, 262144, 20, 60), w("new", 1, 65536, 1, 3, True), w("new-with-enough-contacts", 9, 262144, 1, 3, True), case("while-the-node-leaves", [53], {"wait": [0, 0]}, live=9, moved=262144, new=False, leaves=True),
        n("first-action", True, 0, 1, 0, 0), n("twelfth-action", True, 11, 3, 8, 8), n("thirteenth-action", False, 12, 1, 0), n("enough-contacts-and-copies", False, 5, 4, 4, 9), n("one-key-has-three-copies", True, 5, 9, 9, 3), n("three-contacts-and-many-copies", True, 5, 3, 9, 9),
        n("alone", False, 0, 0, 0, 0), n("alone-again", False, 7, 0, 1, 1), f("without-a-live-contact", [rare, "contact", rare], 2, [1, 2, 3, 6], 0, 3),
        case("without-a-live-contact-after-one-action", [36], {"tasks": ["contact", rare, "contact"]}, "The node slept, and every contact answered last more than 30 minutes ago", last=2, work=[1, 2, 3, 6], live=0, turns=3, new=False, done=1),
        asks("alone-the-one-heard-from-last", "c2", "68/5", c(1, 30000), c(2, 2400), c(3, 2000, retry=30, unanswered=1), alone=True), asks("alone-nobody-twice-before-all-were-asked", "c2", "68/5", c(1, 30000), c(2, 2400), c(3, 2000, retry=0, unanswered=1), alone=True),
        asks("alone-in-the-second-round", "c2", "68/5", c(1, 30000, retry=0, unanswered=1), c(2, 2400, retry=0, unanswered=1), c(3, 2000, retry=0, unanswered=2), alone=True), asks("alone-after-an-error-code", "c1", "68/5", c(1, 30000), c(2, 2000, unanswered=1), alone=True, note="The question to c2 brought an error code. That is no answer, and the question did not fail"), asks("alone-the-last-one-of-a-round", "c1", "68/5", c(1, 30000, retry=0, unanswered=1), c(2, 2400, retry=0, unanswered=2), c(3, 2000, retry=0, unanswered=2), alone=True),
        asks("alone-in-a-neighbour-region", "c1", "7/4", c(1, 2000, "70/5"), c(2, 2400), alone=True), asks("alone-and-every-wait-goes-on", None, None, c(1, 2400, retry=1, unanswered=1), c(2, 2000, retry=30, unanswered=1), alone=True, note="The action tries a candidate or a former contact"),
        *(case(what, [36], {"only_by_timer": yes}, ran_last=ran) for what, yes, ran in (("first-start", False, None), ("starts-again-after-59-minutes", True, 3599), ("starts-again-after-one-hour", False, 3600))),
        n("starts-again-and-again", False, 0, 1, 0, before=[5 * i for i in range(1, 13)]), n("one-action-was-too-long-ago", True, 0, 1, 0, before=[*(5 * i for i in range(1, 12)), 3700]), n("the-last-one-that-is-left", False, 1, 1, 0, before=[*(5 * i for i in range(1, 12)), 3700]),
        case("reads-back-when-it-is-due", [35, 36], {"keys": [None, "b", None, "a", "c", None]}, "null: task 1 has no work and leaves its turn to the next one", due={"a": 7200, "b": 3600, "c": 10800}, waiting=[], turns_at=[3599, 3600, 7199, 7200, 10800, 10801]),
        case("a-change-comes-first", [35, 36], {"keys": ["b", "c", "a"]}, "b and c were not published since the change", due={"a": 3600}, waiting=["b", "c"], turns_at=[3600, 3660, 3720]),
        case("times-of-reading-back", [35], {"waits": [900, 3600, 7200, 14400, 28800]}, readings=5),
        case("notices-wait", [37], {"asks_for_notices": False}, since=8, others_wait=True), case("one-copying-action-in-ten", [37], {"asks_for_notices": True}, since=9, others_wait=True), case("nothing-else-waits", [37], {"asks_for_notices": True}, since=0, others_wait=False),
        case("next-revision", [35], {"signs_next": [1944000, 3888000]}, life=7776000, withdrawn=False), case("the-delegation-ends-before-the-record", [35, 7], {"signs_next": [216000, 432000]}, "After 10 days no holder returns the record any more", life=7776000, withdrawn=False, delegation=864000), case("the-delegation-ends-after-the-record", [35, 7], {"signs_next": [1944000, 3888000]}, life=7776000, withdrawn=False, delegation=8640000), case("a-withdrawal-is-not-signed-again", [35], {"signs_next": None}, life=7776000, withdrawn=True),
        row("eight-returned-it-each-time", [35], [.25, 1, 2, 4, 8, 8, 8], returned=[8] * 6), row("three-returned-it-at-the-third-reading", [35], [.25, 1, 2, 1, 2, 4], returned=[8, 8, 3, 9, 8]), row("seven-are-not-enough", [35], [.25, 1, 1, 2], returned=[7, 7, 8]),
        row("waits-of-copying", [36], [0, 1, 2, 4, 8, 8, 1, 2, 0, 1], "A new contact is due at once, and so is one that had more", brought=["new"] + ["nothing"] * 4 + ["new", "nothing", "more", "new"]), row("copying-that-never-brings-anything", [36], [0, 1, 2], brought=["nothing"] * 2),
        row("no-page-on-the-first-try", [28, 36], [0, 0, 0, 1], "An unanswered question and a busy contact tell nothing about the records", brought=["interrupted", "interrupted", "nothing"]),
        row("retry-after-a-copy-wait", [28, 36], [0, 1, 2, 0, 4, 0, 1], "Continue the waits after a retry until a completed copy brings a new record", brought=["nothing", "nothing", "interrupted", "nothing", "interrupted", "new"]),
        row("waits-of-a-neighbour-region", [36, 38], [0, 1, 2, 4, 1, 2, 1, 2], "At the fourth check a contact was gone, and at the sixth the count was 11", checks=[[0, 12], [0, 12], [0, 14], [1, 13], [0, 12], [0, 11], [0, 12]]), row("a-region-with-three", [36, 38], [0, 1, 1], "MSH-038 allows no earlier check", checks=[[0, 3], [0, 3]]),
        asks("nobody-is-asked-while-somebody-answers", None, None, c(1, 239), c(2, 1000, "7/4"), c(3, 1700, "68/7"), c(4, 1799, "8/1"), c(5, 500, None)), asks("nobody-answered-for-240-seconds", "c4", "8/1", c(1, 240), c(2, 1000, "7/4"), c(3, 1700, "68/7"), c(4, 1799, "8/1"), c(5, 500, None)),
        asks("four-live-contacts", "c4", "68/7", c(1, 10), c(2, 20, "7/4"), c(3, 1799, "8/1"), c(4, 1800, "68/7"), c(5, 30, None), note="c4 is not live any more. It is asked for what is new in the smaller region"), asks("a-wider-contact-is-silent-longest", "c2", "68/5", c(1, 300), c(2, 900, "/0")),
        asks("a-contact-that-failed-goes-first", "c2", "7/4", c(1, 10), c(2, 1000, "7/4", retry=0), c(3, 1700), c(4, 1800), c(5, 500), c(6, 20), note="Its wait is over"), asks("a-contact-that-failed-still-waits", "c3", "68/5", c(1, 300), c(2, 1800, "7/4", retry=1), c(3, 1700)),
        asks("near-alone-for-a-contact-without-a-region", "c2", None, c(1, 300), c(2, 900, None)), asks("near-alone-for-a-node-without-a-region", "c2", None, c(1, 300), c(2, 900), own=None),
        *(case(what, [36], {"tried": who}, candidates=many, former_contacts=former, last_one=last) for what, who, many, former, last in (("a-former-contact-once-an-hour", "former contact", 9, 1, 3600), ("a-candidate-within-the-hour", "candidate", 9, 1, 3599), ("no-former-contact", "candidate", 9, 0, 3600), ("nobody-to-try", None, 0, 1, 3599))),
        due("a-new-contact-makes-a-key-due", True, 3, "ab", "abc"), due("no-new-contact-changes-nothing", False, 0, "ab", "ab", note="Nobody kept the record, and it still waits for its time"), due("a-contact-less-changes-nothing", False, 0, "ab", "b"), due("one-contact-in-place-of-another", True, 0, "ab", "ac"),
        due("four-known-copies-are-enough", False, 4, "ab", "abc"), due("a-new-contact-after-599-seconds", False, 0, "a", "ab", 599), due("a-new-contact-after-600-seconds", True, 0, "a", "ab", 600),
        case("a-key-that-everybody-refuses", [36], {"publishes": "b"}, "9 nodes refused a, so 9, 5 and 8 are compared", copies_and_refusals={"a": [0, 9], "b": [2, 3], "c": [4, 4]}), case("fewest-copies-without-refusals", [36], {"publishes": "b"}, copies_and_refusals={"a": [3, 0], "b": [2, 0]}),
        case("known-copies-stay-after-a-start", [36], {"new": False}, "The copies were known before the node ended. So a power cut does not make every node new", actions=0, live=4, copies={"key 0": 8, "key 1": 4}, before_the_start=[]),
        n("a-card-begins-the-count-again", True, 12, 1, 0, before_the_card=12), n("twelve-actions-after-the-card", False, 24, 1, 0, before_the_card=12), n("a-card-after-starting-again-and-again", True, 3, 1, 0, before=twelve, before_the_card=3),
        starts("the-first-contact", True, 0, 1, 0, 0), starts("one-key-has-three-known-copies", True, 0, 1, 8, 3), starts("four-known-copies-of-each-key", False, 0, 1, 4, 8), starts("the-second-action", False, 1, 1, 0, 0), starts("starts-again-and-again-with-a-first-contact", False, 0, 1, 0, before=twelve, note="The node is not new"),
        starts("no-own-key-to-publish", False, 0, 1),
        starts("last-fast-turn-after-restart", True, 0, 1, 3, before=twelve[:-1]),
        starts("all-twelve-turns-within-the-hour", False, 0, 1, 0, before=twelve[:-1] + [3599]),
        starts("oldest-turn-exactly-an-hour-ago", True, 0, 1, 0, before=twelve[:-1] + [3600]),
        case("the-first-turn-after-the-first-contact-publishes", [36], {"tasks": [fast, fast, rare, fast]}, "The third action with few contacts would try a candidate. The fifth does", last=2, work=[1, 2, 3, 6], live=1, turns=4, new=True, done=2, first=True), case("the-first-turn-comes-at-once", [36], {"wait": [0, 0]}, live=1, moved=65536, new=True, first=True),
        t("first-change", 0, 600), t("second-change", 590, 10), t("withdrawal", 0, 10, True),
        case("one-second-short-after-restart", [35, 36], {"after": 1},
             "The last action of this slot started 300 seconds before the stop and 299 seconds passed since then.",
             passed=599, withdrawn=False),
        case("changed-after-a-withdrawal", [35], {"after": 599},
             "A withdrawal started its own action one second ago.", passed=1, withdrawn=False),
        t("withdraw-after-one-second", 0, 1, True),
        first("the-first-turn-offers-before-it-looks", ["c1"], ["n2", "n3"], [met("c1")], [found("c1", True), found("n2"), found("n3", region="8/1")]),
        first("a-contact-elsewhere-gets-no-first-offer", ["c1", "c3"], ["n4"], [met("c1", "8/1"), met("c2", "0/1"), met("c3", "a/3")], [found("c1", True, "8/1"), found("c3", True, "a/3"), found("n4", region="b/4")], note="Nobody would look for the record at c2"),
        first("a-contact-whose-region-is-not-known", ["c1"], ["n3"], [met("c1", None), met("c2", "c/2")], [found("c1", True, "8/1"), found("n3", region="8/1")]),
        first("who-took-it-gets-no-second-offer", ["c1"], ["n2"], [met("c1")], [found("c1"), found("n2")], note="c1 answered kept and does not return the record at the lookup"),
        first("no-live-contact-covers-the-key", [], ["n2", "n3"], [met("c1", "0/1")], [found("n2", region="8/1"), found("n3", region="a/3")], note="The turn begins with the lookup"),
        first("a-later-turn-begins-with-the-lookup", [], ["c1"], [met("c1")], [found("c1"), found("n2", True, "8/1")], first=False),
        first("the-revision-after-the-choice-goes-to-the-first-contact-too", ["c1"], ["c1", "n2", "n3"], [met("c1")], [found("c1", True), found("n2"), found("n3", True, "8/1")], rules=[35, 36, 38], note="c1 has the revision without a region, and n3 took it from somebody else", chooses=True)])


def places():
    o = lambda i, drawn, issuer=None, group=None, **k: {"slot": f"s{i}", "issuer": issuer or f"i{i}", "group": group or f"g{i}", "drawn": drawn, **k}
    f = lambda what, kept, room, offered, own_key=False, note=None: case(what, [39], {"kept": [f"s{i}" for i in kept]}, note, places=room, own_key=own_key, offered=offered)
    six = [o(1, 5), o(2, 1), o(3, 4), o(4, 2), o(5, 3), o(6, 0)]
    same = [o(i, i, issuer="one") for i in range(17)]
    write("places", "Which slots a holder keeps for one key. offered are the offers in the order of their arrival. A slot that comes again is a copy, here from another address group. group is the address group that brought the record, and drawn the place of the slot in the local random draw, where a lower one stays. places is the number of places, 1,024 in the text. own_key says that the key is the id key of the issuer. by_the_issuer marks a notice by the issuer of its subject, which the holder has.", [
        f("half-longest-and-half-drawn", [1, 2, 4, 6], 4, six), f("enough-places", [1, 2, 3, 4, 5, 6], 6, six), f("sixteen-of-one-issuer", range(16), 40, same), f("id-key-of-the-issuer", range(17), 40, same, own_key=True),
        f("contradiction-counts-once", range(16), 40, [same[0], {**same[0], "second": True}] + same[1:16], note="s0 comes twice, the second time with another record of the same revision. Both are kept"),
        f("flood-came-first", [1, 2, 5, 6], 4, [o(1, 3, group="b"), o(2, 1, group="b"), o(3, 2, group="b"), o(4, 4, group="b"), o(5, 5, group="c"), o(6, 6, group="d")]),
        f("second-of-one-group", [1, 2, 3, 4], 4, [o(1, 5, group="a"), o(2, 4, group="b"), o(3, 3, group="c"), o(4, 2, group="d"), o(5, 1, group="d")], note="d has two and the others have one. The half of d that was held longest is s4, so the lowest draw does not help s5"),
        f("brought-by-two", [1, 2, 4, 5], 4, [o(1, 1, group="x"), o(2, 2, group="x"), o(3, 3, group="x"), o(4, 4, group="x"), o(4, 4, group="a"), o(5, 5, group="c")], note="s4 counts for a, which brought one record. So one of the three of x leaves"),
        f("copied-before-their-issuers-came", [1, 2, 3, 4], 4, [*(o(i, i, group="x") for i in (1, 2, 3)), o(1, 1), o(2, 2), o(3, 3), o(4, 4, group="y"), o(5, 0, group="y")], note="A neighbour x had them first. Each counts for its own issuer, so y has the most"),
        f("notice-by-the-issuer-of-the-subject", [1, 2, 6, 7], 4, [*six, o(7, 9, by_the_issuer=True)], note="It came last and has the worst place in the draw, and is kept all the same. s4 leaves"),
        f("notices-from-one-network", range(17), 40, [o(i, i, group="one") for i in range(17)], note="As long as there are places, nobody gives way"),
        f("a-flood-of-notices-pushes-out-none-of-the-issuer", [1, 5, 6], 3, [*(o(i, i, group="x") for i in range(1, 5)), o(5, 9, issuer="one", group="x", by_the_issuer=True), o(6, 8, group="b"), o(7, 0, group="x")], note="s5 is by the issuer of the subject and takes no part, although x brought it too. x has the most of the others, so s7 leaves in the end and not s6")])


def books():
    people = sorted([A, B, C, D])
    new = name("new member")
    book = book_record(members=people)
    me = digest(book)
    second = {**book, "book": me, "previous": me, "term": "1", "members": sorted([A, B, C, new]), "enter_by": day(3), "nonce": "n1", "issued_at": day(1)}
    third = {**second, "previous": digest(second), "term": "2", "nonce": "n2"}
    other = name("another new member")
    smaller = {**second, "members": sorted([A, B, new, other]), "nonce": "n3"}  # a quorum of the old members is 3
    yes = lambda who, about=second: consent(who, about)
    keeper = name("keeper of the older ledger")
    taken = {**book, "carried": {"last": "old ledger, entry 812", "state": {"count": "0", "root": "shake256-512:" + "0" * 128}, "keeper": keeper}, "nonce": "n4"}
    head = {"type": "wwap.checkpoint", "version": 1, "book": me, "term": "0", "epoch": "0", "writer": A, "size": "0", "root": raw_digest(b""), "state": {"count": "0", "root": "shake256-512:" + "0" * 128}, "issued_at": day(0), **SIGNED}
    covers = cosign(D, "checkpoint", head, me, {"size": "0", "root": raw_digest(b"")})
    everybody = [yes(who) for who in (A, B, C, new)]
    f = lambda what, expect, record, listed=("book",), consents=(), **more: case(what, [44], expect, record=record, listed=list(listed), consents=list(consents), **more)
    spare = sorted(name("standby member %d" % i) for i in range(5))
    s, t, u, v, w = spare
    guard = {"standby": spare, **GUARDED, "standby_quorum": 3}
    watched = {**second, **guard, "nonce": "n5"}  # the book gets standby members
    guarded = {**book, **guard, "nonce": "n6"}
    next_ = {**second, "book": digest(guarded), "previous": digest(guarded)}
    lighter = {**next_, **guard, "standby": spare[1:], "members": sorted([A, B, C, s]), "nonce": "n7"}  # the first standby member takes the place of D
    slower = {**lighter, "silent_seconds": 1200}
    overlap = {**guarded, "writers": [A, D, B, s]}
    promoted = {**lighter, "book": digest(overlap), "previous": digest(overlap), "writers": [A, s, B]}
    later = {**promoted, "writers": [A, B, s]}
    start = {"size": "40", "root": name("root of the ended term")}
    rescue = {**next_, "members": sorted([A, B, s, t]), "writers": [A, s], "rescue": {"from": start, "last_covered": day(0), "old_members": sorted([A, B])}, "enter_by": None, "nonce": "n8"}  # C and D are lost
    lonely = {**rescue, "book": me, "previous": me}
    stranger = {**rescue, "members": sorted([A, B, s, new])}
    one = {**rescue, "rescue": {**rescue["rescue"], "old_members": sorted([A, s])}}
    says = lambda who, what, about=rescue, round="0", start=start: cosign(who, what, about, about["book"], start, epoch=round)
    statements = lambda about=rescue, **k: [says(who, "stop", about, **k) for who in about["rescue"]["old_members"]] + [says(who, "rescue", about, "4", **k) for who in (s, u, w)]
    agree = lambda about=rescue: [yes(who, about) for who in sorted({*about["members"], *about["writers"]} - {A})]
    r = lambda what, expect, about=rescue, listed=("guarded",), said=None, consents=None, note=None: {**case(what, [44], expect, note, record=about, listed=list(listed), consents=agree(about) if consents is None else consents, statements=statements(about) if said is None else said), "of": listed[0]}
    write("books", "Whether a holder can list a record under the name of the book in book. listed names the book records that it lists already, consents and statements came with the offered record, and given are the consents that it lists already. of has the first record of the book, and without it that is book. other_terms is the number of further terms that it lists. The signatures count as checked.", [
        f("first-term", OK, "book", ()), f("next-term", OK, "second", consents=everybody), f("next-term-without-consents", MISSING, "second"), f("the-issuer-agrees-by-its-signature", OK, "second", consents=everybody[1:]), f("a-member-who-stays-is-silent", MISSING, "second", consents=[yes(who) for who in (B, D, new)]),
        f("new-member-is-silent", MISSING, "second", consents=everybody[:3]), f("too-few-old-members", MISSING, "second", consents=[everybody[0], everybody[1], everybody[3]]), f("consents-to-another-record", MISSING, "second", consents=[yes(who, third) for who in (A, B, C, new)]),
        f("half-of-the-old-members", MISSING, "smaller", consents=[yes(who, smaller) for who in (A, B, new, other)]), f("an-old-member-who-leaves-agrees", OK, "smaller", consents=[yes(who, smaller) for who in (A, B, D, new, other)]),
        f("a-term-is-missing", MISSING, "third", consents=[yes(who, third) for who in (A, B, C, new)]), f("another-book", WRONG, {**book, "nonce": "other"}, ()), f("consent", OK, yes(new), ("book", "second")), f("consent-of-an-old-member", OK, yes(D), ("book", "second")), {**f("second-consent-of-one-signer", BUSY, {**yes(D), "issued_at": day(2)}, ("book", "second")), "given": [yes(D)]}, {**f("consent-of-another-signer", OK, yes(C), ("book", "second")), "given": [yes(D)]},
        {**f("consent-to-another-term", OK, yes(new, third), ("book", "second", "third")), "given": [yes(new)]},
        {**f("the-last-of-1024-terms", OK, "second", consents=everybody), "other_terms": 1022}, {**f("more-than-1024-terms", BUSY, "second", consents=everybody), "other_terms": 1023}, f("consent-before-its-record", MISSING, yes(new)), f("consent-of-the-keeper-of-the-older-ledger", OK, yes(keeper, taken), ("taken-over",)), f("consent-of-a-keeper-to-a-book-that-carries-nothing", NOT_YOU, yes(keeper, book)), f("consent-of-a-stranger", NOT_YOU, yes(OTHER), ("book", "second")),
        f("checkpoint", OK, head), f("cosign", OK, covers), f("checkpoint-without-the-book-record", MISSING, head, ()), f("checkpoint-of-an-unknown-term", MISSING, {**head, "term": "1"}), f("next-term-of-another-book", WRONG, {**second, "book": name("other book")}), f("term-that-does-not-follow", WRONG, {**second, "term": "2"}), f("checkpoint-of-another-book", WRONG, {**head, "book": name("other book")}), f("checkpoint-of-a-stranger", NOT_YOU, {**head, "writer": OTHER}), f("checkpoint-of-a-member-who-is-no-writer", NOT_YOU, {**head, "writer": C}), f("cosign-of-a-member-of-another-term", NOT_YOU, {**covers, "issuer": new}, ("book", "second")),
        f("cosign-in-its-own-term", OK, {**covers, "issuer": new, "term": "1"}, ("book", "second")),
        f("standby-members-agree-too", OK, watched, consents=[yes(who, watched) for who in (B, C, new, *spare)]), f("a-new-standby-member-is-silent", MISSING, watched, consents=[yes(who, watched) for who in (B, C, new, s, t, u, v)]), f("consent-of-a-standby-member", OK, yes(w, guarded), ("guarded",)),
        r("a-standby-member-replaces-a-silent-member", OK, lighter, said=[], consents=[yes(who, lighter) for who in (B, C, s)], note="Nobody who stays has to agree again, except a quorum of the members (LDG-059)"), r("the-promoted-standby-member-does-not-agree", MISSING, lighter, said=[], consents=[yes(who, lighter) for who in (B, C, D)]),
        r("standby-already-a-writer", OK, promoted, listed=("overlap",), said=[], consents=[yes(who, promoted) for who in (B, C, s)], note="The promoted writer takes D's place, ahead of B."),
        r("keep-the-later-place-of-the-promoted-writer", MISSING, later, listed=("overlap",), said=[], consents=[yes(who, later) for who in (B, C, s)], note="The narrower consent rule does not cover moving B ahead."),
        r("a-replacement-that-changes-more", MISSING, slower, said=[], consents=[yes(who, slower) for who in (B, C, s)], note="silent_seconds is new, so the standby members have to agree too"),
        r("rescue", OK, note="Two of four old members and three of five standby members take part. A quorum of the old members would be 3"), r("rescue-without-a-statement-of-one-old-member", MISSING, said=statements()[1:]), r("rescue-with-too-few-standby-members", MISSING, said=statements()[:-1]),
        r("rescue-statements-of-two-rounds", MISSING, said=statements()[:-1] + [says(w, "rescue", round="9")]), r("rescue-statement-of-a-stranger", MISSING, said=statements()[:-1] + [says(OTHER, "rescue", round="4")]), r("rescue-without-one-consent", MISSING, consents=agree()[1:]),
        r("rescue-statements-for-another-history", MISSING, said=statements(start={**start, "size": "39"})), r("rescue-statements-for-another-record", MISSING, said=statements(stranger)), r("rescue-of-a-term-without-standby-members", NOT_YOU, lonely, ("book",)), r("rescue-that-brings-a-stranger", NOT_YOU, stranger), r("rescue-with-a-standby-member-among-the-old-ones", NOT_YOU, one, note="Only one old member takes part, and n - q + 1 is 2"),
        *(r(what, expect, record, said=[], consents=[], **k) for what, expect, record, k in (("stop-of-a-member", OK, says(A, "stop"), {}), ("stop-of-a-standby-member", NOT_YOU, says(s, "stop"), {}), ("rescue-seen-of-a-standby-member", OK, says(v, "rescue-seen"), {}), ("rescue-of-a-standby-member", OK, says(v, "rescue"), {}), ("rescue-of-a-member", NOT_YOU, says(A, "rescue"), {}),
          ("rescue-of-a-stranger", NOT_YOU, says(OTHER, "rescue"), {}), ("rescue-statement-in-a-term-without-standby-members", NOT_YOU, says(s, "rescue", lonely), {"listed": ("book",)}),
          ("checkpoint-of-a-rescued-term-beside-a-change-that-was-never-entered", OK, {**head, "book": digest(guarded), "term": "1", "writer": s}, {"listed": ("guarded", "rescue", "lighter"), "note": "Two book records of term 1 are listed, and the writer of the rescued one signed"})))],
        {"book": book, "second": second, "third": third, "smaller": smaller, "taken-over": taken, "guarded": guarded, "overlap": overlap, "lighter": lighter, "rescue": rescue})


def heads():
    true = numbers(300)
    other = true[:20] + [name("other entry %d" % i) for i in range(280)]  # the first 20 entries are the same

    def head(size, history=true, **k):
        return {**{"type": "wwap.checkpoint", "version": 1, "book": name("book"), "term": "0", "epoch": "0", "writer": A, "size": str(size), "root": tree(history[:size])[0], "state": {"count": "0", "root": "shake256-512:" + "0" * 128},
                   "issued_at": day(0), **SIGNED}, **k}

    def tiles(size, position, history=true):
        """The tiles from an entry up to the root of this history, bottom first."""
        out = []
        for level in tree(history[:size])[1]:
            position //= 16
            out.append(level[position].hex())
        return out
    records = {**{f"true-{n}": head(n) for n in (0, 17, 20, 40, 50, 60, 257, 300, *range(101, 118))}, **{f"other-{n}": head(n, other) for n in (30, 40, 50)}, "root-of-no-list-of-40": head(40, root=tree(true[:112])[0]), "true-40-later": head(40, issued_at=day(1)), "third-40": head(40, true[:20] + numbers(300)[100:]), "true-50-next-term": head(50, term="1"), "true-101-next-term": head(101, term="1"), "true-40-next-term": head(40, term="1"), "true-60-next-term": head(60, term="1")}
    turn = {"type": "wwap.turn", "version": 1, "book": name("book"), "term": "0", "epoch": "1", "writer": B, "start": {"size": "40", "root": tree(true[:40])[0]}, "last_covered": day(0), "reason": "silent", "issued_at": day(1), **SIGNED}
    records.update({"turn": turn, "later-turn": {**turn, "epoch": "2"}, "turn-of-the-next-term": {**turn, "term": "1"}})
    start = {"size": "40", "root": tree(true[:40])[0]}
    after = book_record(book=name("book"), previous=name("first book record"), term="1", enter_by=day(3), nonce="n1", issued_at=day(1))
    rescue = {**after, "rescue": {"from": start, "last_covered": day(0), "old_members": sorted([A, B])}, "enter_by": None}
    records.update({"rescue": rescue, "second-rescue": {**rescue, "nonce": "n2"}, "completed": after})
    begins = lambda what="rescue": step("rescue-begins", record=what, start=start)
    offer = lambda what, group, status="kept", tiles=(): step("report", {"status": status} if isinstance(status, str) else status, checkpoint=what, group=group, at=day(1), tiles=list(tiles))
    shows = lambda *names_, proof=False: step("list-heads", {"listed": [digest(records[n]) for n in names_], "proof": proof})
    f = lambda what, *steps, note=None: story(what, [65], list(steps), note)
    report = lambda what, group, expect={"status": "kept"}, at=day(0), tiles=(): step("report", expect, checkpoint=what, group=group, at=at, tiles=list(tiles))
    conflict = refused("BOOK_CONFLICT")
    look = lambda at, tell: step("look", {"tell": tell}, at=at)
    write("heads", "The covered checkpoints of one book at a holder. The history true-n has the first n names of the group roots, and other-n differs from it after the first 20. The signatures and cosigns count as checked. proof tells whether the holder keeps two that contradict each other. The order of listed is free.", [
        f("continues", offer("true-17", "g1"), offer("true-300", "g1", tiles=tiles(300, 16)), shows("true-300")),
        f("continues-a-whole-tile-of-tiles", offer("true-257", "g1"), offer("true-300", "g2", tiles=tiles(300, 256)), shows("true-300")),
        f("root-tile-of-a-wrong-length", report("true-17", "g1"), report("root-of-no-list-of-40", "g2", tiles=tiles(112, 0)[1:]), shows("true-17", "root-of-no-list-of-40", proof=True), note="The root tile of 40 names has 3 names. This one has 7, so the root belongs to no list of this size"),
        f("last-tile-is-full", offer("true-17", "g1"), offer("true-112", "g1", tiles=tiles(112, 16)), shows("true-112")),
        f("the-tiles-come-later", offer("true-17", "g1"), offer("true-40", "g2"), shows("true-17", "true-40"), step("fetched", tiles=tiles(40, 16)), shows("true-40")),
        f("one-tile-is-missing", offer("true-17", "g1"), offer("true-300", "g2", tiles=tiles(300, 16)[1:]), shows("true-17", "true-300"), step("fetched", tiles=tiles(300, 16)[:1]), shows("true-300")),
        f("tiles-of-another-position", offer("true-17", "g1"), offer("true-300", "g2", tiles=tiles(300, 256)), shows("true-17", "true-300")),
        f("an-earlier-one", offer("true-40", "g1"), offer("true-17", "g2", LATE, tiles(40, 16)), shows("true-40")),
        f("the-same-again", offer("true-40", "g1"), offer("true-40", "g2", "known"), shows("true-40")),
        f("the-same-history-again", offer("true-40", "g1"), offer("true-40-later", "g1"), shows("true-40-later"), offer("true-40", "g2", LATE), offer("true-40-next-term", "g1"), shows("true-40-next-term"), note="Two checkpoints with one history need no tiles. The later one stays"),
        f("the-empty-history", offer("true-0", "g1"), offer("true-17", "g1"), shows("true-17"), note="Every history continues it, so no tiles are needed"),
        f("two-continuations", offer("true-20", "g1"), offer("true-40", "g2", tiles=tiles(40, 19)), offer("other-50", "g3", tiles=tiles(50, 39, other)), shows("true-40", "other-50", proof=True), offer("true-60", "g1", conflict, tiles(60, 39)), shows("true-40", "other-50", proof=True)),
        f("the-shorter-one-comes-second", offer("true-20", "g1"), offer("true-50", "g2", tiles=tiles(50, 19)), offer("other-40", "g3"), shows("true-50", "other-40"), step("fetched", tiles=tiles(50, 39)), shows("true-50", "other-40", proof=True)),
        f("the-tiles-were-there-already", offer("true-20", "g1"), offer("true-50", "g2", tiles=tiles(50, 19)), offer("other-30", "g3"), shows("true-50", "other-30", proof=True), note="Position 29 lies in the same tile as position 19"),
        f("a-turn-after-a-proof", report("true-40", "g1"), step("offer-record", record="turn"), report("other-40", "g2"), step("offer-record", conflict, record="later-turn"), shows("true-40", "other-40", proof=True)),
        f("former-members-stop-no-later-term", report("true-40", "g1"), report("true-40-next-term", "g1"), report("other-50", "g2", tiles=tiles(50, 39, other)), shows("true-40-next-term", "other-50", proof=True),
          step("offer-record", record="turn-of-the-next-term"), report("true-60-next-term", "g1", tiles=tiles(60, 39)), shows("true-60-next-term", "other-50", proof=True), note="LDG-024: the holder knew the end of term 0 before, so it keeps and shows what comes from this term, and goes on"),
        f("the-next-term-begins-after-the-proof", report("true-40", "g1"), report("other-40", "g2"), step("term-begins", term="1"), report("true-60-next-term", "g1", conflict, tiles=tiles(60, 39)), shows("true-40", "other-40", proof=True), note="The fault was proven before the holder knew that the term ends, so people decide"),
        f("a-longer-checkpoint-of-a-term-that-a-rescue-ended", offer("true-40", "g1"), begins(), offer("true-60-next-term", "g1", tiles=tiles(60, 39)), offer("true-50", "g2", tiles=tiles(60, 49)), shows("true-60-next-term", "true-50", proof=True), step("offer-record", conflict, record="turn-of-the-next-term"),
          note="The rescue goes on from 40 entries. The ended term had covered 50, so it could still reach its quorum. That is a fault, although true-60 continues true-50 (LDG-024)"),
        f("the-longer-checkpoint-was-there-before-the-rescue", offer("true-50", "g1"), begins(), shows("true-50", proof=True), offer("true-60-next-term", "g2", conflict, tiles(60, 49))),
        f("an-earlier-checkpoint-of-a-term-that-a-rescue-ended", offer("true-40", "g1"), begins(), offer("true-60-next-term", "g1", tiles=tiles(60, 39)), offer("true-17", "g2", LATE, tiles(60, 16)), offer("true-40", "g2", LATE), shows("true-60-next-term"), step("offer-record", record="turn-of-the-next-term"),
          note="Both lie in the history from which the rescue went on"),
        f("another-history-than-that-of-the-rescue", offer("true-17", "g1"), begins(), offer("other-30", "g2"), shows("true-17", "other-30"), step("fetched", tiles=tiles(40, 29)), shows("true-17", "other-30", proof=True), step("offer-record", conflict, record="turn-of-the-next-term")),
        f("a-term-that-a-rescue-ended-contradicts-the-next", begins(), offer("other-30", "g1"), offer("true-60-next-term", "g2", tiles=tiles(60, 29)), shows("other-30", "true-60-next-term", proof=True), step("offer-record", conflict, record="turn-of-the-next-term"), note="After an ordinary change this would stop nothing"),
        f("a-rescue-stops-every-later-term", offer("true-40", "g1"), begins(), step("term-begins", term="2"), offer("true-50", "g2"), shows("true-40", "true-50", proof=True), offer("true-60-next-term", "g1", conflict, tiles(60, 39))),
        f("two-rescues-of-one-term", offer("true-40", "g1"), begins(), step("offer-record", record="turn-of-the-next-term"), begins("second-rescue"), shows("true-40", proof=True), offer("true-60-next-term", "g1", conflict, tiles(60, 39))),
        f("the-holder-learns-later-that-it-was-a-rescue", offer("true-50-next-term", "g1"), offer("other-30", "g2", tiles=tiles(50, 29)), shows("true-50-next-term", "other-30", proof=True), step("offer-record", record="turn-of-the-next-term"), begins("completed"), step("offer-record", conflict, record="turn-of-the-next-term"),
          shows("true-50-next-term", "other-30", proof=True), note="The rescue completed a change that was agreed before, so only the statements stop and rescue show it"),
        f("one-size-and-two-roots", offer("true-40", "g1"), offer("other-40", "g1"), shows("true-40", "other-40", proof=True)),
        f("a-fault-of-an-ended-term-stops-no-later-one", offer("true-50-next-term", "g1"), offer("other-40", "g2"), offer("third-40", "g3"), shows("true-50-next-term", "other-40", "third-40", proof=True), offer("true-101-next-term", "g1", tiles=tiles(101, 49)),
          shows("true-101-next-term", "other-40", "third-40", proof=True), note="Two checkpoints of term 0 contradict each other. The holder knew before that term 1 had begun. It keeps and shows both, and term 1 goes on"),
        f("an-ended-term-without-a-checkpoint-of-the-next", offer("true-40", "g1"), step("term-begins", term="1"), offer("other-40", "g2"), shows("true-40", "other-40", proof=True), step("offer-record", record="turn-of-the-next-term"),
          offer("true-60-next-term", "g1", tiles=tiles(60, 39)), shows("true-60-next-term", "true-40", "other-40", proof=True), note="The holder knows the end of term 0 only from the record of the next term"),
        f("a-proof-is-kept-beyond-the-limit", offer("true-17", "g1"), offer("true-40", "g2"), offer("other-40", "g2"), shows("true-17", "true-40", "other-40", proof=True), note="The second one of this group is no open question, because it contradicts the first"),
        f("a-book-that-hides-its-history", offer("true-17", "g1"), offer("true-40", "g2"), look(day(2, 11, 59, 59), False), look(day(2), True), step("fetched", tiles=tiles(40, 16)), look(day(2), False), note="Nobody returned the tiles for 24 hours"),
        f("one-checkpoint-hides-nothing", offer("true-17", "g1"), look(day(9), False)),
        f("one-from-each-address-group", offer("true-17", "g1"), offer("true-40", "g2"), offer("true-50", "g2", BUSY), offer("true-50", "g3"), shows("true-17", "true-40", "true-50"), offer("true-60", "g2", tiles=tiles(60, 39)), shows("true-17", "true-50", "true-60"), note="true-60 continues the one that this group gave before and takes its place"),
        f("the-sixteen-are-connected-too-late", report("true-17", "g0"), *(report(f"true-{100 + i}", f"g{i}") for i in range(1, 17)), report("true-117", "g17", BUSY),
          step("fetched", tiles=list(dict.fromkeys(t for n in range(101, 117) for t in tiles(n, 16 if n == 101 else n - 2)))), shows("true-116"), step("reporter-looks", {"tell": False}, checkpoint="true-117", since=day(0), at=day(1, 11, 59, 59)),
          step("reporter-looks", {"tell": True}, checkpoint="true-117", since=day(0), at=day(1)), note="The book returns the tiles of the sixteen after 23 hours, and nobody returns those of true-117"),
        f("sixteen-for-one-book", offer("true-17", "g0"), *(offer(f"true-{100 + i}", f"g{i}") for i in range(1, 17)), offer("true-117", "g17", BUSY), shows("true-17", *(f"true-{100 + i}" for i in range(1, 17))))], records)


# 9 Disconnected and delayed delivery
def parcels():
    big = lambda text: parcel(frame=b64(core.frame(38, {"note": text})))
    records = {**{word: big(word) for word in ("one", "two", "six", "ten", "new")}, "for-b": parcel(to=B), "for-c": parcel(to=C), "late": parcel(expires_at=day(1)), "far": parcel(expires_at=day(31, 12, 5, 1)), "nearly-far": parcel(expires_at=day(31, 12, 5))}
    size = len(canonical(records["one"]))
    parts = [{"repeat": "41", "times": 262144}, {"repeat": "42", "times": 38000}]
    pieces = [raw_digest(bytes.fromhex(x["repeat"]) * x["times"]) for x in parts]
    root, ((tile,),) = tree(pieces)
    records["filed"] = parcel(frame=None, file={"name": raw_digest(b"A" * 262144 + b"B" * 38000), "root": root, "count": "2", "size": "300144"})
    bring = lambda what, status="kept", at=day(1): step("deliver-object", {"status": status} if isinstance(status, str) else status, object=what, at=at)
    fetch = lambda what, expect=OK, at=day(1): step("get-object", expect, name=what, at=at)
    put = lambda what, sender, at=day(1), status="kept": step("deliver", {"status": status} if isinstance(status, str) else status, parcel=what, sender=sender, at=at)
    look = lambda who, asker, *names_, at=day(1), refuse=None: step("ask-mailbox", refuse or {"items": [digest(records[n]) for n in names_]}, region=full("to", who), asker=asker, at=at)
    done = lambda who, *names_, state="delivered", at=day(1): step("received", {"status": "kept"}, record=held(1, issuer=who, count=len(names_), root=tree([digest(records[n]) for n in names_])[0], state=state), at=at)
    f = lambda what, *steps, space=8 * size, rules=(46,), note=None: story(what, rules, list(steps), note, space={A: space, B: space})

    def page(limit, room, listed, sent, more=False, resume=False):
        names = [digest(records[n]) for n in listed]
        return step("ask-mailbox", {"items": names, "with": names[:sent], "more": more}, region=full("to", A),
                    asker=A, at=day(1), limit=limit, bytes=room, resume=resume)

    filed = len(canonical(records["filed"]))
    write("parcels", "A mailbox that serves two identities. space gives the bytes that each has, counted as canonical bytes of parcels and as bytes of their files.", [
        f("in-and-out", put("one", "g1"), put("for-b", "g1"), look(A, A, "one"), look(B, B, "for-b"), done(A, "one"), look(A, A)),
        f("ask-again-from-the-same-position", put("one", "g1"), put("two", "g2"),
          page(1, size - 1, ["one"], 0, True), page(1, size, ["one"], 1, True), page(1, size, ["two"], 1, resume=True),
          rules=(18, 19, 22, 46), note="The first parcel did not fit. Ask again from the beginning before using next."),
        f("both-listed-only-one-enclosed", put("one", "g1"), put("two", "g2"),
          page(2, 2 * size - 1, ["one", "two"], 1), page(2, 2 * size, [], 0, resume=True),
          page(2, 2 * size, ["one", "two"], 2), rules=(18, 19, 22, 46),
          note="more is false. Following next skips the second parcel. Asking again from the start gets both."),
        f("position-survives-delivery", put("one", "g1"), put("for-b", "g1"), put("two", "g2"),
          page(1, size, ["one"], 1, True), done(A, "one"), page(1, size, ["two"], 1, resume=True), look(B, B, "for-b"),
          rules=(18, 19, 46), note="Removing the first parcel leaves the position of the second one unchanged."),
        f("the-tile-is-not-in-the-page", put("filed", "g1"), bring(tile.hex()), page(1, filed, ["filed"], 1),
          space=4 * (filed + len(tile)), rules=(22, 46), note="The tile counts against storage. Only the parcel is enclosed."),
        story("different-allowances", [46], [
            put("one", "g1", status=BUSY), put("for-b", "g1"), put("for-b", "g1", status="known"),
            look(A, A), look(B, B, "for-b"),
        ], "The smaller parcel does not fit. The larger fills its own quarter exactly.",
            space={A: 4 * size - 1, B: 4 * len(canonical(records["for-b"]))}),
        story("the-tile-counts-for-its-recipient", [46], [
            put("filed", "g1"), put("for-b", "g1", status=BUSY), bring(tile.hex()), bring(parts[0], BUSY),
            fetch(root), look(A, A, "filed"), look(B, B),
        ], "Only the first recipient has room. The tile uses the last bytes of the group's quarter.",
            space={A: 4 * (len(canonical(records["filed"])) + len(tile)), B: 4 * len(canonical(records["for-b"])) - 1}),
        f("only-the-recipient-asks", put("one", "g1"), look(A, B, refuse=NOT_YOU), look(A, None, refuse=NOT_YOU)),
        f("no-other-question-shows-it", put("one", "g1"), step("ask-mailbox", {"items": []}, region="/0", asker=A, at=day(1)), step("ask-mailbox", {"items": []}, region="/0", asker=None, at=day(1))),
        f("the-same-parcel-again", put("one", "g1"), put("one", "g2", status="known"), done(A, "one"), put("one", "g1", status="known"), look(A, A)), f("a-file-beside-a-parcel", bring(parts[0], UNWANTED), put("filed", "g1"), bring(tile.hex()), bring(parts[0]), bring(parts[0], "known"), bring(parts[1]), fetch(pieces[0]), step("get-by-name", refused("NOT_HELD"), parcel="filed"), put("one", "g1", status=BUSY), put("one", "g2"),
          step("received", {"status": "kept"}, record=held(1, issuer=A, count=1, root=tree([digest(records["filed"])])[0], state="delivered"), at=day(1)), fetch(root, refused("NOT_HELD")), fetch(pieces[0], refused("NOT_HELD")), bring(parts[0], UNWANTED), put("two", "g1"), look(A, A, "one", "two"),
          space=4 * (len(canonical(records["filed"])) + 128 + 300144), note="The parcel and its file fill the quarter of g1 exactly"),
        f("a-file-goes-with-its-parcel", put("filed", "g1"), bring(tile.hex()), bring(parts[0]), bring(parts[1], BUSY), fetch(pieces[0], at=day(20, 11, 59, 59)), fetch(pieces[0], refused("NOT_HELD"), at=day(20)),
          space=4 * (len(canonical(records["filed"])) + 128 + 262144), note="The quarter of g1 has no room for the second piece"),
        f("not-served", put("for-c", "g1", status=UNWANTED)),
        f("a-carrier-took-it", put("one", "g1"), done(OTHER, "one"), look(A, A, "one")), f("held-is-not-delivered", put("one", "g1"), done(A, "one", state="held"), look(A, A, "one")), f("another-parcel-was-delivered", put("one", "g1"), done(A, "two"), look(A, A, "one"), note="The same answer as for a parcel that the mailbox has"),
        f("two-names-in-one-statement", put("one", "g1"), put("two", "g2"), step("received", WRONG, record=held(1, issuer=A, count=2, root=tree([digest(records["one"]), digest(records["two"])])[0], state="delivered"), at=day(1)), look(A, A, "one", "two"), note="Each parcel is confirmed alone, so a mailbox needs no other list"),
        f("get-shows-nothing", put("one", "g1"), step("get-by-name", ABSENT, parcel="one"), step("get-by-name", ABSENT, parcel="two")), f("somebody-else-received-it", put("one", "g1"), done(B, "one"), look(A, A, "one")),
        f("expires", put("one", "g1"), look(A, A, "one", at=day(20, 11, 59, 59)), look(A, A, at=day(20))), f("already-over", put("late", "g1", status=LATE), rules=(45,)), f("too-far-ahead", put("far", "g1", status=LATE), put("nearly-far", "g1"), rules=(45,)),
        f("a-quarter-for-one-address-group", put("one", "g1"), put("two", "g1", status=BUSY), put("two", "g2"), look(A, A, "one", "two"), space=4 * size), f("a-delivered-parcel-leaves-its-name", put("one", "g1"), step("received", {"status": "kept"}, record=held(1, issuer=A, count=1, root=tree([digest(records["one"])])[0], state="delivered"), at=day(1)), put("two", "g1", status=BUSY), put("two", "g2"), look(A, A, "two"), space=4 * size, note="A quarter has room for exactly one parcel. The delivered one still takes 200 bytes of it"),
        f("full", put("one", "g1"), put("two", "g2"), put("six", "g3"), put("ten", "g4"), put("new", "g5", status=BUSY), put("one", "g6", status="known"), look(A, A, "one", "two", "six", "ten"), space=4 * size)], records)


def frame(operation, body, flags=0):
    """WIR-045, written here and not in the reference."""
    data = canonical(body)
    return b"WWAP\x53" + bytes([operation]) + flags.to_bytes(2, "big") + len(data).to_bytes(4, "big") + data


def packs():
    body = lambda *records, objects=(): {"evidence": NONE, "records": list(records), "objects": [b64(o) for o in objects], "receipt": False}
    a, b, c, message = listing(0), node(), card(), parcel()
    end = lambda names_, **k: body(held(1, count=len(names_), root=tree(names_)[0], **k))
    one, two = frame(41, body(b, a, objects=[b"x"])), frame(41, body(c, message))
    first, all_ = [digest(b), digest(a), raw_digest(b"x")], [digest(b), digest(a), raw_digest(b"x"), digest(c), digest(message)]
    last = frame(41, end(all_))
    says = lambda frames, names_, state, code=None: {"frames": frames, "names": names_, "state": state, "code": code}
    good, k = one + two + last, len(one)
    put = lambda data, at, value: data[:at] + bytes([value]) + data[at + 1:]
    f = lambda what, expect, data, note=None: case(what, [49], expect, note, bytes=data.hex())
    changed = frame(41, body(c, {**message, "expires_at": day(19)}))
    twice = [digest(a), digest(a)]
    other = {**end(all_)["records"][0], "issuer": OTHER}
    copy_of_file = held(1, kind="file", of=name("file"), size="786432")
    write("packs", "Whole files in hexadecimal. names are those of the records and objects in the complete frames, without the list at the end. The signatures are placeholders and are not reported.", [
        f("complete", says(3, all_, "complete"), good), f("another-issuer-signs-the-list", says(3, all_, "complete"), one + two + frame(41, body(other))), f("empty-file", says(0, [], "unknown", "MALFORMED"), b""), f("without-a-list", says(2, all_, "unknown"), one + two), f("one-name-twice", says(3, twice, "complete"), frame(41, body(a)) * 2 + frame(41, end(twice))),
        f("a-frame-is-missing", says(2, all_[3:], "incomplete"), two + last), f("frames-in-another-order", says(3, all_[3:] + first, "incomplete"), two + one + last), f("a-frame-twice", says(4, first + all_, "incomplete"), one + good),
        f("a-record-was-changed", says(3, first + [digest(c), digest({**message, "expires_at": day(19)})], "incomplete"), one + changed + last), f("list-is-not-at-the-end", says(3, first + [held_name(end(first)), *all_[3:]], "unknown"), one + frame(41, end(first)) + two, "A list counts only at the end. Before that it is a record like others"),
        f("list-with-a-record-beside-it", says(3, all_ + [held_name(end(all_)), digest(a)], "unknown"), one + two + frame(41, body(end(all_)["records"][0], a)), "The list stands alone in its frame"),
        f("last-record-speaks-of-a-file", says(3, all_ + [digest(copy_of_file)], "unknown"), one + two + frame(41, body(copy_of_file))),
        f("list-with-a-wrong-count", says(3, all_, "incomplete"), one + two + frame(41, body({**end(all_)["records"][0], "count": "4", "to": "4"}))),
        f("cut-in-a-header", says(1, first, "unknown", "MALFORMED"), good[:k + 11]), f("cut-in-a-body", says(1, first, "unknown", "MALFORMED"), good[:k + 500]), f("cut-in-the-list", says(2, all_, "unknown", "MALFORMED"), good[:-1]), f("first-frame-is-cut", says(0, [], "unknown", "MALFORMED"), good[:20]),
        f("magic", says(1, first, "unknown", "MALFORMED"), put(good, k, 0x56)), f("version", says(1, first, "unknown", "MALFORMED"), put(good, k + 4, 0x54)), f("another-operation", says(1, first, "unknown", "UNSUPPORTED_RECORD"), put(good, k + 5, 40)), f("a-response", says(1, first, "unknown", "MALFORMED"), put(good, k + 7, 1)),
        f("length-above-the-limit", says(1, first, "unknown", "TOO_LARGE"), good[:k + 8] + (2097153).to_bytes(4, "big") + good[k + 12:]), f("length-one-too-short", says(1, first, "unknown", "MALFORMED"), good[:k + 8] + (len(two) - 13).to_bytes(4, "big") + good[k + 12:]), f("body-is-not-json", says(1, first, "unknown", "MALFORMED"), put(good, k + 12, 0x5b)),
        f("body-without-a-member", says(1, first, "unknown", "MALFORMED"), one + frame(41, without(body(c), "receipt"))), f("bytes-behind-the-list", says(3, all_ + [held_name(end(all_))], "unknown", "MALFORMED"), good + b"\x00", "The list is no longer the end, so nobody knows whether something is missing")])


def held_name(body):
    return digest(body["records"][0])


def bundles():
    def crc(data, poly=0x82F63B78, ones=0xFFFFFFFF, size=4):  # CRC-32C with a table, or CRC-16 X-25
        table = []
        for i in range(256):
            for _ in range(8):
                i = (i >> 1) ^ (poly * (i & 1))
            table.append(i)
        value = ones
        for byte in data:
            value = (value >> 8) ^ table[(value ^ byte) & 255]
        return (value ^ ones).to_bytes(size, "big")
    x25 = 0x8408, 0xFFFF, 2
    assert crc(b"123456789").hex() == "e3069283" and crc(b"123456789", *x25).hex() == "906e"
    block = lambda start: start + b"\x44" + crc(start + b"\x44" + bytes(4))
    text = lambda x: b"\x78" + bytes([len(x)]) + x.encode()
    me, sender = NODE.replace(":", "."), OTHER.replace(":", ".")
    payload = frame(41, {"evidence": NONE, "records": [parcel()], "objects": [], "receipt": False})
    milliseconds = (NOON + 86400 - 946684800) * 1000
    primary = lambda to=me, number=b"\x07", lifetime=b"\x1a" + (1814400000).to_bytes(4, "big"): block(b"\x89\x07\x00\x02\x82\x01" + text(f"//{to}/msg") + b"\x82\x01" + text(f"//{sender}/") + b"\x82\x01\x00\x82\x1b" + milliseconds.to_bytes(8, "big") + number + lifetime)
    data = lambda x: (bytes([0x40 + len(x)]) if len(x) < 24 else b"\x59" + len(x).to_bytes(2, "big")) + x
    other = lambda kind, number, content: block(b"\x86" + bytes([kind if kind < 24 else 0x18]) + (bytes([kind]) if kind > 23 else b"") + bytes([number, 0, 2]) + data(content))
    age, hops, load = other(7, 2, b"\x19\x03\xe8"), other(10, 3, b"\x82\x18\x20\x03"), other(1, 1, payload)
    whole = b"\x9f" + primary() + age + hops + load + b"\xff"
    given = {"to": NODE, "sender": OTHER, "created": milliseconds, "number": 7, "lifetime": 1814400000, "age": 1000, "hops": 3, "payload": payload.hex()}
    f = lambda what, expect, value: case(what, [51], expect, me=NODE, bytes=value.hex())
    inside = {"names": [digest(parcel())]}
    spoiled = bytearray(whole)
    spoiled[-20] ^= 1
    more = other(1, 1, frame(41, {"evidence": NONE, "records": [parcel(to=B)], "objects": [], "receipt": False}))
    twice = lambda what, yes, second: case(what, [48], {"second_copy": yes}, bytes=whole.hex(), again=second.hex())
    long, two = frame(41, {"evidence": NONE, "records": [parcel(), listing()], "objects": [], "receipt": False}), lambda n: bytes([n]) if n < 24 else b"\x18" + bytes([n]) if n < 256 else b"\x19" + n.to_bytes(2, "big")
    dated, days = b"\x1b" + milliseconds.to_bytes(8, "big"), b"\x1a" + (1814400000).to_bytes(4, "big")
    first = lambda created, lifetime, part=b"": block((b"\x8b\x07\x01" if part else b"\x89\x07\x00") + b"\x02\x82\x01" + text(f"//{me}/msg") + b"\x82\x01" + text(f"//{sender}/") + b"\x82\x01\x00\x82" + created + b"\x07" + lifetime + part)
    fragment = lambda begin, end, offset=None: b"\x9f" + first(dated, days, (offset or two(begin)) + two(len(long))) + age + hops + other(1, 1, long[begin:end]) + b"\xff"
    beside = lambda unknown: b"\x9f" + primary() + age + unknown + hops + load + b"\xff"
    short = b"\x86\x01\x01\x00\x01" + data(payload) + b"\x42"
    ends = lambda what, expect, value, at: {**f(what, expect, value), "at": at}
    write("bundles", "Bundles in hexadecimal. second_copy tells whether again is recognised as a second copy of bytes. created and lifetime are in milliseconds, and created counts from 2000-01-01T00:00:00Z. names are those of the objects that arrive at the node in me. fragments has all fragments of one bundle, and at is the clock of the node.", [
        case("made", [51], {"bytes": whole.hex()}, bundle=given), f("read", inside, whole), f("other-block-numbers-and-order", inside, b"\x9f" + primary() + other(10, 5, b"\x82\x18\x20\x03") + other(7, 9, b"\x00") + load + b"\xff"), f("a-further-block", inside, b"\x9f" + primary() + age + other(192, 4, b"\x01") + hops + load + b"\xff"),
        f("only-the-payload", inside, b"\x9f" + primary() + load + b"\xff"), f("spoiled", FORM, bytes(spoiled)), f("cut", FORM, whole[:-1]), f("only-the-payload-without-a-bundle", FORM, payload), f("cut-in-a-block", FORM, whole[:40]), f("cut-in-a-length", FORM, whole[:whole.index(b"\x1b") + 3]), f("text-with-a-length-of-nine-bytes", FORM, whole[:5] + b"\xff" + whole[6:]), f("a-byte-behind-the-end", FORM, whole + b"\x00"), f("another-node", WRONG, b"\x9f" + primary(sender) + age + hops + load + b"\xff"), f("too-many-hops", LATE, b"\x9f" + primary() + age + other(10, 3, b"\x82\x18\x20\x18\x21") + load + b"\xff"),
        f("a-further-block-without-a-checksum", inside, beside(b"\x85\x18\xc0\x04\x00\x00" + data(b"\x01"))), f("payload-with-crc-16", inside, b"\x9f" + primary() + age + hops + short + crc(short + bytes(2), *x25) + b"\xff"), f("payload-with-a-wrong-crc-16", FORM, b"\x9f" + primary() + age + hops + short + bytes(2) + b"\xff"),
        case("two-fragments", [51], {"names": [digest(parcel()), digest(listing())]}, "The second one arrives first", me=NODE, fragments=[fragment(500, len(long)).hex(), fragment(0, 500).hex()]),
        case("an-offset-of-0-in-three-bytes", [51], FORM, "RFC 9171 section 4.1 asks for the shortest form of each number", me=NODE, fragments=[fragment(500, len(long)).hex(), fragment(0, 500, b"\x19\x00\x00").hex()]),
        f("a-hop-count-of-3-in-two-bytes", FORM, b"\x9f" + primary() + age + other(10, 3, b"\x82\x18\x20\x18\x03") + load + b"\xff"),
        f("an-unknown-block-asks-to-delete-the-bundle", FORM, beside(block(b"\x86\x18\xc0\x04\x04\x02" + data(b"\x01")))),
        ends("at-the-end-of-its-lifetime", inside, whole, day(22)), ends("past-its-lifetime", LATE, whole, day(22, 12, 0, 1)), ends("past-its-lifetime-by-its-age", LATE, b"\x9f" + first(b"\x00", b"\x19\x03\xe7") + age + hops + load + b"\xff", day(1)),
        f("hops-at-the-limit", inside, b"\x9f" + primary() + age + other(10, 3, b"\x82\x18\x20\x18\x20") + load + b"\xff"),
        twice("older-and-further-on-its-way", True, b"\x9f" + primary() + other(7, 2, b"\x19\x07\xd0") + other(10, 3, b"\x82\x18\x20\x04") + load + b"\xff"), twice("another-payload-under-the-same-name", False, b"\x9f" + primary() + age + hops + more + b"\xff"), twice("another-number", False, b"\x9f" + primary(number=b"\x08") + age + hops + load + b"\xff"),
        f("payload-is-not-the-last-block", FORM, b"\x9f" + primary() + load + age + b"\xff")])


if __name__ == "__main__":
    for group in (names, copies, keys, regions, roots, paths, earlier_roots, files, feeds, forms, slots, refusals, reports, refusal_lists, followed_lists, advisories, finds, founds, filters, bodies, levels, addresses, contacts, sources, states, attempts, clocks, lookups, repairs, restarts, timers, places, books, heads, parcels, packs, bundles):
        group()
