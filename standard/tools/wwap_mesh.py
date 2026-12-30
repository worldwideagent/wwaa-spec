"""The rules of WWAP Mesh as short, readable Python. The text in mesh.md decides. Standard library only.

It opens no connection, asks no clock and draws no random number: whoever calls it says what happened, when, and what was drawn.
"""
import hashlib
import ipaddress
import re
from collections import Counter
from itertools import combinations

import wwap_core as core
from wwap_core import Refused, canonical, digest, raw_digest, seconds, unb64

PIECE, MESSAGE, MOST = 262144, 1048576, 16
HOUR, DAY = 3600, 86400
LIFE = 90 * DAY
MOST_BESIDE = 80  # MSH-021: the issuer signs the book record, so 15 other writers, 13 members, 13 standby members and 13 members of the term before can agree, and 13 can say stop and 13 rescue
CONTACT_GAP = 600  # MSH-035: two lookups of one key because of a new contact are at least so many seconds apart
REGION_GAP = HOUR  # MSH-038: a neighbour region is checked at most once in so many seconds
LONGEST_LIST = 16777216
ALWAYS_CRITICAL = ("filter/1", "placement/1")
NEVER_CRITICAL = {"contact/1": ("wwap.node", "wwap.listing"), "left-out/1": ("wwap.found",), "refusal-list/1": ("wwap.listing",)}  # with the records in which they have a meaning
IN_CONFIDENCE = ("child-abuse", "intimate-image", "objection", "private-data")
UNSIGNED = ("wwap.card", "wwap.parcel")
BOOKS = ("wwap.book", "wwap.book-consent", "wwap.turn", "wwap.checkpoint", "wwap.cosign")
OF_ISSUER = ("wwap.node", "wwap.listing", "wwap.feed", "wwap.notice", "wwap.sealing-key")
OF_IDENTITY = ("wwap.identity", "wwap.delegation", "wwap.revocation")


def need(condition, code, detail):
    if not condition:
        raise Refused(code, detail)


def ascending(values):
    return all(a < b for a, b in zip(values, values[1:]))


# 3 Names, keys and the tree
def check_name(name, data):
    """MSH-001. Whether these bytes are the record or the other object with this name."""
    need(data, "MALFORMED", "no bytes")
    need(len(data) <= PIECE, "TOO_LARGE", "object")
    if raw_digest(data) == name:
        return "bytes"
    try:
        record = core.parse(data)
        if canonical(record) == data and digest(record) == name:
            return "record"
    except (Refused, KeyError, ValueError):
        pass
    raise Refused("BINDING_MISMATCH", "the bytes do not have this name")


def clean_copy(copies, keys):
    """MSH-001. One copy with the signatures of all copies that are worth passing on. keys are those of the signer in the evidence, by key_id."""
    kept = {}
    for record in copies:
        need(digest(record) == digest(copies[0]), "BINDING_MISMATCH", "copies of another record")
        for item in record["signatures"]:
            if item["suite"] == keys.get(item["key_id"], {}).get("suite") and item["key_id"] not in kept:
                try:
                    core._verified({**record, "signatures": [item]}, keys)
                except Refused:
                    continue
                kept[item["key_id"]] = item
    unknown = any(item["key_id"] not in keys for record in copies for item in record["signatures"])
    need(kept, "EVIDENCE_MISSING" if unknown else "SIGNATURE_INVALID", "no signature is left")
    return {**copies[0], "signatures": list(kept.values())[:MOST]}


def key(kind, value):
    """MSH-002. 128 hexadecimal digits."""
    return hashlib.shake_256(b"shake256-512\0wwap.key/1\0" + kind.encode("ascii") + b"\0" + value.encode("ascii")).hexdigest(64)


def keys_of(record, book=None):
    """MSH-002. Every pair of kind and value under which a record is listed. A consent does not contain the name of its book, so book gives it."""
    kind, topics = record["type"], []
    if kind in OF_IDENTITY:
        return [("id", record["identity"] or digest(record))]
    found = [("id", record["issuer"])] if kind in OF_ISSUER else []
    if kind == "wwap.listing":
        for topic in record["topics"]:
            parts = topic.split("/")
            topics += ["/".join(parts[:n]) for n in range(3, len(parts) + 1)]
    if kind == "wwap.node":
        topics = ["/wwap/" + role for role in record["roles"] if core.fits("/wwap/" + role, "mesh.topic")]
    if kind == "wwap.held":
        found.append(("object", record["of"]["name"] or record["root"]))
    if kind == "wwap.notice":
        found.append(("object", record["subject"]))
    if kind == "wwap.witness" and len(record["subjects"]) <= 16:
        found += [("object", name) for name in record["subjects"]]
    if kind in BOOKS:
        found.append(("object", book or record["book"] or digest(record)))
    if kind == "wwap.parcel":
        found.append(("to", record["to"]))
    return found + [("topic", topic) for topic in sorted(set(topics))]


def region(text):
    """MSH-003. The number that the first bits form, and how many they are."""
    match = re.fullmatch(r"([0-9a-f]*)/(0|[1-9][0-9]{0,2})", text)
    need(match, "MALFORMED", "region")
    digits, bits = match.group(1), int(match.group(2))
    spare = 4 * len(digits) - bits
    need(bits <= 512 and 0 <= spare < 4, "MALFORMED", "length of a region")
    value = int(digits or "0", 16)
    need(value % (1 << spare) == 0, "MALFORMED", "unused bits")
    return value >> spare, bits


def region_text(value, bits):
    size = (bits + 3) // 4
    return (f"{value << (4 * size - bits):0{size}x}" if size else "") + f"/{bits}"


def cut(text, bits):
    """The region of the first bits of a region, or of a key."""
    value, have = region(text if "/" in text else text + "/512")
    return region_text(value >> (have - min(bits, have)), min(bits, have))


def shared(a, b):
    """How many leading bits two regions have in common, at most those of the wider one."""
    (x, n), (y, m) = region(a), region(b)
    least = min(n, m)
    return least - ((x >> (n - least)) ^ (y >> (m - least))).bit_length()


def inside(a, b):
    """Whether region a lies inside region b."""
    return shared(a, b) == region(b)[1]


def neighbour(own, i):
    """MSH-032. N(i)."""
    return region_text(region(cut(own, i + 1))[0] ^ 1, i + 1)


def _bytes(name):
    return bytes.fromhex(name.split(":")[1])


def rows(names):
    """MSH-004. The lists from the names up to the root, and the tiles are groups of 16 in them."""
    out = [list(names)]
    while len(out) == 1 or len(out[-1]) > 1:
        out.append([raw_digest(b"".join(map(_bytes, out[-1][i:i + 16]))) for i in range(0, len(out[-1]), 16)])
    return out


def root(names):
    return rows(names)[-1][0] if names else raw_digest(b"")


def path(names, index):
    tiles = b""
    for row in rows(names)[:-1]:
        index //= 16
        tiles += b"".join(map(_bytes, row[16 * index:16 * index + 16]))
    return tiles


def check_path(name, index, count, tiles, top):
    need(0 <= index < count, "BINDING_MISMATCH", "position")
    while True:
        group, place = divmod(index, 16)
        size = 64 * min(16, count - 16 * group)
        tile, tiles = tiles[:size], tiles[size:]
        need(len(tile) == size and tile[64 * place:64 * place + 64] == _bytes(name), "BINDING_MISMATCH", "tile")
        name, index, count = raw_digest(tile), group, (count + 15) // 16
        if count == 1:
            return need(not tiles and name == top, "BINDING_MISMATCH", "root")


def earlier_root(old, longer):
    """MSH-004. The root over the first old names. longer has the rows of the longer list, checked against its root."""
    need(old <= len(longer[0]), "BINDING_MISMATCH", "longer than the longer list")
    if old == 0:
        return raw_digest(b"")
    n, level, carry = old, 0, None
    while True:
        group = (n - 1) // 16
        names = longer[level][16 * group:n]
        if carry:
            names[-1] = carry
        carry, n, level = raw_digest(b"".join(map(_bytes, names))), group + 1, level + 1
        if group == 0:
            return carry


def compare(old, new, tiles):
    """MSH-004 and MSH-065. Two histories as (count, root), the shorter one first, and the tiles at hand by name. True when the new one continues the old one, False when it does not, None when a tile is missing."""
    (n, top), (count, name) = old, new
    if n in (0, count):
        return top == (name if n else raw_digest(b""))
    counts, found = [count], {}
    while counts[-1] > 1:
        counts.append((counts[-1] + 15) // 16)
    for level in reversed(range(len(counts) - 1)):
        group, place = divmod((n - 1) // 16 ** level, 16)
        tile = tiles.get(name)
        if tile is None:
            return None
        if len(tile) != 64 * min(16, counts[level] - 16 * group):
            return False
        found[level, group] = tile
        name = "shake256-512:" + tile[64 * place:64 * place + 64].hex()
    level, carry = 0, b""
    while True:
        group = (n - 1) // 16
        have = found[level, group][:64 * (n - 16 * group)]
        carry = _bytes(raw_digest(have[:len(have) - len(carry)] + carry))
        n, level = group + 1, level + 1
        if group == 0:
            return _bytes(top) == carry


def pieces(data):
    """MSH-005. What a parcel or a holder says about a file."""
    names = [raw_digest(data[i:i + PIECE]) for i in range(0, len(data), PIECE)]
    return {"name": raw_digest(data), "root": root(names), "count": str(len(names)), "size": str(len(data))}


# 4 Replacement and withdrawal
def slot(record):
    """MSH-006, or None for a record that is never replaced."""
    kind = record["type"]
    more = {"wwap.node": (), "wwap.listing": ("listing_id",), "wwap.feed": ("feed_id",), "wwap.sealing-key": ("method",)}
    if kind == "wwap.held":
        return kind, record["issuer"], record["of"]["kind"], record["of"]["name"] or record["root"]
    return (kind, record["issuer"], *(record[name] for name in more[kind])) if kind in more else None


# 5 Records
HOST = r"(\[[0-9A-Fa-f:.]+\]|[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?)(:[1-9][0-9]{0,4})?"
ADDRESS = {"https": "https://" + HOST + r"(/[^/?#]+)*", "https-quic": "https://" + HOST + r"(/[^/?#]+)*", "frame-websocket": "wss://" + HOST, "frame-stream": "tls://" + HOST,
           "mailbox": r"shake256-512:[0-9a-f]{128}", "bpv7": r"dtn://shake256-512\.[0-9a-f]{128}/msg"}
SORTED = {"wwap.node": ("roles",), "wwap.listing": ("topics", "nodes", "languages", "places"), "wwap.witness": ("subjects",), "wwap.find": ("types",)}


def check_form(record, expected):
    """What one record shows alone, without its signatures."""
    for name, places in NEVER_CRITICAL.items():
        if record.get("type") in places and isinstance(record.get("extensions"), dict) and name in record["extensions"]:
            need(core.fits(record["extensions"][name], name) and name not in record.get("critical_extensions", ()), "MALFORMED", name)
    if record.get("type") in UNSIGNED or record.get("type") in ("wwap.find", "wwap.found") and "signatures" not in record:
        need(record.get("version") == 1, "UNSUPPORTED_RECORD", "version")
        need(record["type"] == expected, "BINDING_MISMATCH", "another record type")
        need(core.fits(record, expected), "MALFORMED", "schema")
        given, critical = record.get("extensions", {}), record.get("critical_extensions", [])
        need(ascending(critical), "MALFORMED", "order of critical extensions")
        need(all(name in given and name in ALWAYS_CRITICAL for name in critical), "UNSUPPORTED_CRITICAL", "extension")
    else:
        core.check_record(record, expected, core.EXTENSIONS + ALWAYS_CRITICAL)
    given = record.get("extensions", {})
    for name in ALWAYS_CRITICAL:
        need(name not in given or core.fits(given[name], name) and name in record.get("critical_extensions", []), "MALFORMED", name)
    need(all(ascending(record[name]) for name in SORTED.get(expected, ())), "MALFORMED", "order")
    for item in record.get("at", []) + [at for peer in record.get("peers", []) + record.get("near", []) for at in peer["at"]]:
        need(re.fullmatch(ADDRESS.get(item["binding"], ".*"), item["address"]), "MALFORMED", "address")
    for text in [record.get("region")] + [node["region"] for node in record.get("near", [])]:
        need(text is None or region(text), "MALFORMED", "region")
    if "revision" in record and slot(record):
        issued, end = seconds(record["issued_at"]), seconds(record["expires_at"])
        need(int(record["revision"]) <= issued, "MALFORMED", "revision")
        need(issued < end <= issued + LIFE and (end == issued + LIFE or not record["withdrawn"]), "MALFORMED", "period")
    for name in set(MORE) & {expected}:
        MORE[name](record)
    if "filter/1" in given:
        _filter_form(given["filter/1"])
    if expected == "wwap.found" and "left-out/1" in given:
        need(ascending([(x["issuer"], x["listing_id"]) for x in given["left-out/1"]["lists"]]), "MALFORMED", "order of the lists")
    if "placement/1" in given:
        need(expected != "wwap.found" or len(given["placement/1"]) == len(record["items"]), "BINDING_MISMATCH", "one placement for each item")
        need(all((p["status"] == "paid") == (p["payer"] is not None) == (p["amount"] is not None) for p in given["placement/1"]), "BINDING_MISMATCH", "placement")
    return record


def _node(record):
    need(not record["withdrawn"] or not record["at"] and record["region"] is None and record["listed"], "BINDING_MISMATCH", "a withdrawn node is nowhere, and everybody may know it")


def _listing(record):
    need(not any(topic.startswith("/wwap/") for topic in record["topics"]), "MALFORMED", "reserved topic")
    need(ascending([item["digest"] for item in record["evidence"]]), "MALFORMED", "order of evidence")
    need(len(record["facts"]) <= 32 and all(core.fits(name, "name") for name in record["facts"]), "MALFORMED", "facts")
    given = record.get("extensions", {})
    if "refusal-list/1" in given and not record["withdrawn"]:
        file = given["refusal-list/1"]
        need(record["kind"] == "module" and record["summary"] and "contact/1" in given, "MALFORMED", "a list without criteria or contact")
        need(file is None or 0 < int(file["size"]) <= LONGEST_LIST, "MALFORMED", "size of the list")
        need(file is None or int(file["count"]) == (int(file["size"]) + PIECE - 1) // PIECE, "BINDING_MISMATCH", "count of a file")


def _held(record):
    kind, name, count, size = record["of"]["kind"], record["of"]["name"], int(record["count"]), record["size"]
    need(int(record["from"]) < int(record["to"]) <= count, "BINDING_MISMATCH", "positions")
    need((name is None) == (kind == "set") and (size is None) == (kind != "file"), "BINDING_MISMATCH", "members of this kind")
    need(kind != "file" or count == (int(size) + PIECE - 1) // PIECE, "BINDING_MISMATCH", "count of a file")
    need(kind != "set" or record["from"] == "0" and record["to"] == record["count"], "BINDING_MISMATCH", "a set is whole")
    need(record["state"] == "held" or kind == "set" and count == 1, "BINDING_MISMATCH", "one name is delivered")


def _find(record):
    need((record["issuer"] is None) == (record["audience"] is None) == ("signatures" not in record), "BINDING_MISMATCH", "half signed")


def _parcel(record):
    need((record["frame"] is None) != (record["file"] is None), "BINDING_MISMATCH", "frame or file")
    if record["file"]:
        need(int(record["file"]["size"]) > 190000, "MALFORMED", "this fits into the frame")
        need(int(record["file"]["count"]) == (int(record["file"]["size"]) + PIECE - 1) // PIECE, "BINDING_MISMATCH", "count of a file")
    else:
        data = unb64(record["frame"])
        need(len(data) <= 190000, "MALFORMED", "frame above the limit")
        if record["seal"] is None:
            core.unframe(data)


MORE = {"wwap.node": _node, "wwap.listing": _listing, "wwap.held": _held, "wwap.find": _find, "wwap.parcel": _parcel}


def _filter_form(rule):
    need(rule and all(ascending(rule[name]) for name in ("kinds", "availability", "places", "languages", "evidence", "issuers") if name in rule), "MALFORMED", "filter")
    need(all(fact["op"] == "eq" or type(fact["value"]) is int for fact in rule.get("facts", ())), "MALFORMED", "only integers have an order")


def matches(rule, listing):
    """MSH-040."""
    one = lambda name, values: name not in rule or any(v in rule[name] for v in values)
    if not (one("kinds", [listing["kind"]]) and one("availability", [listing["availability"]]) and one("places", listing["places"]) and one("languages", listing["languages"])
            and one("evidence", [item["kind"] for item in listing["evidence"]]) and one("issuers", [listing["issuer"]])):
        return False
    most, price = rule.get("max_price"), listing["price"]
    if most and (price is None or (price["asset_id"], price["exponent"]) != (most["asset_id"], most["exponent"]) or int(price["amount"]) > int(most["amount"])):
        return False
    for fact in rule.get("facts", ()):
        have, want = listing["facts"].get(fact["name"]), fact["value"]
        if type(have) is not type(want) or not {"eq": have == want, "le": fact["op"] == "le" and have <= want, "ge": fact["op"] == "ge" and have >= want}[fact["op"]]:
            return False
    return True


def follow(seen, head, names, missing, at, kept=()):
    """MSH-013. seen has the count and root up to which a reader applied every notice, names those of the new head, missing the positions that nobody returned, and kept the other heads of this feed that the reader has."""
    count, old = int(head["count"]), int(seen["count"])
    need(count == len(names) and head["root"] == root(names), "BINDING_MISMATCH", "tiles of another head")
    earlier = [seen] + [other for other in kept if int(other["revision"]) < int(head["revision"])]
    continues = all(int(x["count"]) <= count and earlier_root(int(x["count"]), rows(names) if names else [[]]) == x["root"] for x in earlier)
    void = head["withdrawn"] or any(other["revision"] == head["revision"] for other in kept) or seconds(at) >= seconds(head["expires_at"])
    gaps = [n for n in missing if old <= n < count]
    return {"continues": continues, "missing": gaps, "warn": not continues or bool(gaps) or void}


# 5.6 Advisories
ALWAYS_OFFERED = ("wwap:verify/1", "wwap:caller/1", "wwap:provider/1", "wwap:mesh-reader/1", "wwap:mesh-node/1")
MOST_ADVISORIES = 1024


def advisory(notice):
    """MSH-071. The value of advisory/1, or None when the extension has no effect and the notice is an ordinary dispute."""
    value = notice.get("extensions", {}).get("advisory/1")
    if notice["type"] != "wwap.notice" or value is None:
        return None
    need("advisory/1" not in notice.get("critical_extensions", ()), "MALFORMED", "never critical")
    return value if notice["kind"] == "disputed" and core.fits(value, "advisory/1") and notice["subject"] == raw_digest(canonical(value)) else None


class Advisories:
    """MSH-071. What the software of one operator does with advisories. suites are the signature suites that it accepts. Instants are texts, which all have one
    form and sort like the times. A thing asked for is (target, name, effect)."""

    def __init__(self, suites):
        self.suites, self.followed, self.number, self.kept = list(suites), {}, None, set()
        self.held, self.words, self.ended, self.shown, self.dropped, self.now = {}, {}, {}, [], Counter(), ""
        self.asked, self.effects = {}, {}  # who asks for what, when enough issuers do, and since when it has an effect

    def follow(self, issuer, feed, at):
        self._until(at)
        if self.followed.get(issuer) != feed:
            self.held = {k: v for k, v in self.held.items() if k[0] != issuer}
        self.followed[issuer] = feed
        self._settle()

    def leave(self, issuer, at):
        self._until(at)
        del self.followed[issuer]
        self.held = {key: items for key, items in self.held.items() if key[0] != issuer}
        self._settle()

    def choose(self, number, at):
        """The operator sets how many issuers must ask."""
        self._until(at)
        self.number = number
        self._settle()

    def keep(self, target, name, at):
        """The operator decides to keep this suite or profile."""
        self._until(at)
        self.kept.add((target, name))
        self._settle()

    def delegation_ends(self, issuer, delegation, effective_at, at):
        """WIR-023. At at the software first holds a revocation or a newer identity record that ends this delegation."""
        self._until(at)
        end = max(effective_at, at)
        self.ended[issuer, delegation] = min(end, self.ended.get((issuer, delegation), end))
        self._settle()

    def arrives(self, notice, at, by=None, feed=None):
        """A verified notice from anybody. by names the delegation that signed it, and feed the feed in which the software has found it, if any."""
        self._until(at)
        value, issuer = advisory(notice), notice["issuer"]
        need(seconds(notice["issued_at"]) <= seconds(at) + 300, "NOT_CURRENT", "WIR-009")
        need(self.ended.get((issuer, by), FOR_GOOD) > at, "NOT_AUTHORIZED", "the delegation has ended")
        if not value or issuer not in self.followed:
            return
        self.shown.append({"issuer": issuer, **value, "reason": notice["reason"], "issued_at": notice["issued_at"]})
        if feed == self.followed[issuer]:
            key = issuer, value["target"], value["name"]
            old, issued = self.held.get(key), notice["issued_at"]
            if not old or issued > old["issued_at"]:
                self.held[key] = {"issued_at": issued, "from": notice["applies_from"], "digest": digest(notice), "effect": value["effect"], "by": by}
            elif issued == old["issued_at"] and old["digest"] != digest(notice):
                old["digest"] = None  # The tie survives a repeat or a change of authority.
            self._settle()
            self._drop(issuer)

    def _until(self, at):
        """Delegations that ended and dates that came since the last step."""
        dates = {v["from"] for v in self.held.values() if v["from"]}
        for when in sorted(end for end in dates.union(self.ended.values()) if self.now < end <= at):
            self.now = when
            self._settle()
        self.now = at

    def _settle(self):
        """Keep the newest instant even when its notice no longer counts."""
        self.words = {k: v for k, v in self.held.items() if v["digest"] and self.ended.get((k[0], v["by"]), FOR_GOOD) > self.now}
        asks, enough = {}, self.number or (1 if len(self.followed) == 1 else 2)
        for (issuer, target, name), word in self.words.items():
            if (word["from"] or "") <= self.now:
                asks.setdefault((target, name, word["effect"]), []).append(issuer)
        self.asked = {what: sorted(issuers) for what, issuers in asks.items() if len(issuers) >= enough and what[:2] not in self.kept}
        self.effects = {what: since for what, since in self.effects.items() if what in self.asked and since < self.now}
        begin = {what for what in self.asked if what not in self.effects and not (what[2] == "stop-feature" and what[1] in ALWAYS_OFFERED)}
        accepted = self.accepted()
        retired = {what for what in begin if what[2] == "retire-suite" and what[1] in accepted}
        self.effects.update({what: self.now for what in (begin - retired if len(retired) == len(accepted) else begin)})

    def _drop(self, issuer):
        """At most 1,024 of one issuer. Those with an effect stay, then the newest."""
        own = {key: word for key, word in self.words.items() if key[0] == issuer}
        if len(own) > MOST_ADVISORIES:
            key = min(own, key=lambda key: ((*key[1:], own[key]["effect"]) in self.effects, own[key]["issued_at"], key[2]))
            del self.held[key]
            self.dropped[issuer] += 1
            self._settle()

    def accepted(self):
        """The suites that the software accepts now."""
        return [name for name in self.suites if ("suite", name, "retire-suite") not in self.effects]

    def state(self, at):
        """What the operator can see. no-effect: enough issuers ask for this, and it does nothing."""
        self._until(at)
        thing = lambda what: dict(zip(("target", "name", "effect"), what))
        return {"effects": [{**thing(what), "since": self.effects[what]} for what in sorted(self.effects)], "suites": self.accepted(), "shown": list(self.shown),
                "kept": [{"issuer": issuer, "target": target, "name": name, "effect": word["effect"]} for (issuer, target, name), word in sorted(self.words.items(), key=lambda pair: pair[0])],
                "told": [{"about": "limit", "issuer": issuer, "dropped": n} for issuer, n in sorted(self.dropped.items())]
                + [{"about": "no-effect", **thing(what), "issuers": self.asked[what]} for what in sorted(self.asked) if what not in self.effects]}


# 2 and 6 Levels, groups and near
def group(binding, address):
    """The address group. address is the IP address that is used, or null when the binding has none."""
    if address is None:
        return binding
    ip = plain(address)
    return f"{ipaddress.ip_network((ip, 16 if ip.version == 4 else 28), strict=False)}"


def plain(address):
    """An IPv4 address that stands inside an IPv6 address counts as IPv4."""
    ip = ipaddress.ip_address(address)
    if ip.version == 6 and any(ip in ipaddress.ip_network(net) for net in ("::ffff:0:0/96", "64:ff9b::/96")):
        return ipaddress.ip_address(int(ip) & 0xffffffff)
    return ip


NEVER, INSIDE = ([ipaddress.ip_network(net) for net in nets] for nets in (
    ("0.0.0.0/8", "127.0.0.0/8", "169.254.0.0/16", "224.0.0.0/4", "::/128", "::1/128", "fe80::/10", "ff00::/8"),
    ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "100.64.0.0/10", "fc00::/7")))


def allowed(address, source=None, opened=False):
    """MSH-028. Whether a node of the mesh public opens a connection to a host that a remote record names. source is the address at the other end of the connection that brought the record, and opened tells whether the node opened it."""
    ip, other = plain(address), plain(source) if source else None
    within = lambda x, nets: [net for net in nets if x is not None and x.version == net.version and x in net]
    if within(ip, NEVER):
        return False
    return not within(ip, INSIDE) or ip == other or opened and within(ip, INSIDE) == within(other, INSIDE)


def host(address):
    """MSH-028. What counts as one host."""
    ip = plain(address)
    return str(ip) if ip.version == 4 else str(ipaddress.ip_network((ip, 64), strict=False))


def reference_bits(own, regions=()):
    """Section 2. The bits of the own region, or the lower median of those of the contacts."""
    if own is not None:
        return region(own)[1]
    bits = sorted(region(text)[1] for text in regions if text is not None)
    return bits[(len(bits) - 1) // 2] if bits else 0


def fitting(have, wanted, bits):
    return have is not None and inside(wanted, have) and region(have)[1] >= bits - 2


def level(have, wanted, bits):
    """MSH-020. have is the region of the node, wanted the key or region in question, bits the reference bits. A larger pair is a higher level."""
    if have is None:
        return 0, 0
    if fitting(have, wanted, bits):
        return 513, 0
    return shared(have, wanted), int(inside(wanted, have))


def few_groups(contacts):
    return len({c["group"] for c in contacts}) < 8


def near(contacts, wanted, bits, drawn):
    """MSH-020. contacts are in the order in which the node learned to know them, and drawn is the order in which their names were drawn."""
    ok = [c for c in contacts if c.get("answered", 0) < DAY]
    by_name, count = {c["id"]: c for c in ok}, Counter()
    rank = lambda name: level(by_name[name]["region"], wanted, bits)

    def take(names, places):
        out = []
        for name in names:
            where = by_name[name]["group"]
            if len(out) < places and (count[where] < 2 or few_groups(contacts)):
                out.append(name)
                count[where] += 1
        return out

    oldest = [c["id"] for c in ok[:(len(ok) + 1) // 2]]
    first = take(sorted(oldest, key=rank, reverse=True), 8) if wanted is not None else []
    rest = take([name for name in drawn if name in by_name and name not in first], 16 - len(first))
    return first + (sorted(rest, key=rank, reverse=True) if wanted is not None else rest)


# 6 Find, get and put
def listings_only(question):
    """MSH-040 and MSH-041. A filter narrows even an empty list of types."""
    return question["types"] == ["wwap.listing"] or "filter/1" in question.get("extensions", {})


def question_part(question):
    """MSH-019. The last part of next."""
    rule = question.get("extensions", {}).get("filter/1")
    return raw_digest(canonical([question["mesh"], question["region"], question["types"], rule])).split(":")[1][:16]


def resume(question, order):
    """The position from which a node goes on whose present order has this name."""
    name, position, part = (question["after"] or "..").split(".")
    return int(position) if (name, part) == (order, question_part(question)) else 0


def overlap(a, b):
    return inside(a, b) or inside(b, a)


class Store:
    """The records that a node lists. Signatures count as checked, and signers are those whose evidence the node has, or null for everybody."""

    def __init__(self, own="/0", mesh="public", order="a", signers=None, evidence=None, held_back=(), directory=False, id=None):
        self.id = id
        self.directory, self.grants = directory, {}
        self.own, self.mesh, self.order, self.signers, self.evidence, self.held_back = own, mesh, order, signers, evidence or {}, held_back
        self.listed, self.marks, self.received, self.ended, self.newest, self.nonces = {}, {}, 0, [], {}, {}
        self.decisions, self.lists, self.met, self.files, self.objects = [], {}, {}, {}, set()  # MSH-066 and MSH-070

    def take(self, record, at, by=None, book=None):
        """MSH-006, MSH-007, MSH-016 and MSH-021: the result for one offered record. by names the delegation that signed it."""
        name, now, known = digest(record), seconds(at), None
        self.clear(at)
        try:
            need(record["type"] in PUBLIC and record.get("listed", True) and record.get("state") != "delivered", "NOT_WANTED", "never listed here")
            if record["type"] in core.SCHEMA:
                check_form(record, record["type"])
            place, revision = slot(record), int(record.get("revision", 0))
            mark = self.marks.get(place) if place else None
            begins, ends = seconds(record.get("issued_at") or "1970-01-01T00:00:00Z"), seconds(record.get("expires_at") or FOR_GOOD)
            need(begins <= now + 300 and now < ends, "NOT_CURRENT", "period")
            if self.refusal(lambda about: concerns(about, record), at):
                if (record.get("issuer"), by) not in self.gone:
                    self._meet(name, record, place, revision, max(begins, now) + LIFE, book)
                raise Refused("NOT_WANTED", "refused by choice")
            if name in self.listed:
                return {"name": name, "status": "known", "code": None, "known": None}
            evidence, again = self.signers is None or record[core.SIGNER.get(record["type"], "issuer")] in self.signers, mark and name in mark["names"]
            if mark and revision <= mark["revision"] and not again:
                known = mark["names"][0]
                if revision == mark["revision"] and len(mark["names"]) < 2 and evidence:
                    mark["names"].append(name)
                    self._list(name, record, place, by, book)
                raise Refused("NOT_CURRENT", "not a higher revision")
            need(evidence, "EVIDENCE_MISSING", "signer")
            need((record.get("issuer"), by) not in self.gone, "NOT_AUTHORIZED", "the delegation has ended")
        except Refused as error:
            return {"name": name, "status": "refused", "code": error.code, "known": known}
        if place and not again:
            self.listed, self.met = ({n: x for n, x in held.items() if x["slot"] != place} for held in (self.listed, self.met))
            self.marks[place] = {"revision": revision, "names": [name], "until": max(begins, now) + LIFE}
        self._list(name, record, place, by, book)
        if record["type"] == "wwap.revocation":
            self.ended.append(record)
        if record["type"] == "wwap.delegation":
            self.grants[record["identity"], record["delegation_id"]] = seconds(record["expires_at"])
        return {"name": name, "status": "kept", "code": None, "known": None}

    def _list(self, name, record, place, by, book):
        self.received += 1
        self.listed[name] = {"record": record, "slot": place, "by": by, "position": self.received, "keys": [key(*pair) + "/512" for pair in keys_of(record, book)]}

    def clear(self, at):
        """What a node stops returning, and which marks it may forget."""
        now = seconds(at)
        late = {grant for grant, end in self.grants.items() if end <= now}  # this ends only records with a slot
        ended = {(r["identity"], name) for r in self.ended if seconds(r["effective_at"]) <= now for name in r["delegation_ids"]}
        for r in sorted((x["record"] for x in self.listed.values() if x["record"]["type"] == "wwap.identity"), key=lambda r: int(r["sequence"])):
            self.newest[r["identity"] or digest(r)] = r
        ended |= {(r["identity"], r["delegation_id"]) for r in (x["record"] for x in self.listed.values()) if r["type"] == "wwap.delegation" and self._older(r)}
        self.listed = {n: x for n, x in self.listed.items() if now < seconds(x["record"].get("expires_at", FOR_GOOD)) and self._signed(x, ended | late if x["slot"] else ended)}
        self.marks = {place: mark for place, mark in self.marks.items() if now < mark["until"]}
        self.gone = ended  # these delegations stay ended, also when the revocation was dropped
        if not self.decisions and not self.lists:
            self.met = {}
            return
        refused = {n: x for n, x in self.listed.items() if self.refusal(lambda about: concerns(about, x["record"]), at)}
        self.met = {n: x for n, x in self.met.items() if now < seconds(x["until"]) and self.refusal(lambda about: concerns(about, x, n), at)}
        for name, x in refused.items():
            del self.listed[name]
            self._remember(name, x["record"], x["slot"], x["keys"])

    def _meet(self, name, record, place, revision, until, book):
        """MSH-066. What the node keeps of a refused record. Of the record itself it needs only type, issuer, slot and end."""
        mark, names = self.marks.get(place) if place else None, [key(*pair) + "/512" for pair in keys_of(record, book)]
        if self.signers is not None and record["issuer"] not in self.signers or mark and revision < mark["revision"]:
            return
        if place and (not mark or revision > mark["revision"]):
            self.listed, self.met = ({n: x for n, x in held.items() if x["slot"] != place} for held in (self.listed, self.met))
            self.marks[place] = mark = {"revision": revision, "names": [], "until": until}
        if mark and name not in mark["names"]:
            mark["names"] = (mark["names"] + [name])[:2]
        if not mark or name in mark["names"]:
            self._remember(name, record, place, names)

    def _remember(self, name, record, place, keys):
        """MSH-066. Keep just the mark for a withdrawal. Never keep the body of a refused record."""
        if not record.get("withdrawn") and all(sum(k in x["keys"] for x in self.met.values()) < 1024 for k in keys):
            self.met[name] = {"type": record["type"], "issuer": record.get("issuer"), "slot": place,
                              "until": record.get("expires_at", FOR_GOOD), "keys": keys}

    def refusal(self, covered, at):
        """MSH-066 and MSH-070. covered tells whether a refusal about this object, listing or issuer is meant. Nothing, or the class and the lists of the refusal that counts."""
        now = seconds(at)
        own = [d for d in self.decisions if covered(d["about"]) and (d["until"] is None or now < seconds(d["until"]))]
        if own:
            first = max(own, key=lambda d: 2 if "object" in d["about"] else d["about"]["listing_id"] is not None)
            return None if first["keep"] else {"class": first["class"], "lists": []}
        lists = [pair for pair, x in sorted(self.lists.items()) if now < seconds(x["until"]) and any(now < seconds(e["until"]) and covered(e["about"]) for e in x["entries"])]
        return {"class": None, "lists": lists} if lists else None

    def decide(self, about, at, keep=False, until=None, reason=None):
        """The operator refuses this, or decides to keep it. reason is a report class or null."""
        self.decisions = [d for d in self.decisions if d["about"] != about] + [{"about": about, "keep": keep, "until": until, "class": reason}]
        self.objects -= {name for name in self.objects if self.refusal(lambda other: self._part(other, name), at)}
        self.clear(at)

    def end(self, about, at):
        """The operator ends the refusal or the decision to keep."""
        self.clear(at)
        self.decisions = [d for d in self.decisions if d["about"] != about]

    def follow(self, listing, entries, at, agreed=False, classes=None):
        """MSH-070. A verified revision of a list that the operator chose. agreed tells that the operator has seen how many records it would refuse."""
        self.clear(at)
        pair, held = (listing["issuer"], listing["listing_id"]), len(self.listed)
        before = self.lists.get(pair)
        revision = int(listing["revision"])
        need(not before or revision > before["revision"], "NOT_CURRENT", "the list has not advanced")
        if classes is None and before:
            classes = before["classes"]
        self.lists[pair] = {
            "revision": revision, "until": listing["expires_at"], "classes": classes,
            "entries": [e for e in entries if not listing["withdrawn"] and (classes is None or e["class"] in classes)],
        }
        hit = sum(1 for x in self.listed.values() if self.refusal(lambda about: concerns(about, x["record"]), at))
        waits = not agreed and (not before or hit > 16 and 20 * hit > held)
        if waits:
            self.lists.pop(pair)
            self.lists.update({pair: before} if before else {})
        self.clear(at)
        return {"would_refuse": hit, "asks_the_operator": waits}

    def leave(self, issuer, listing_id, at):
        self.clear(at)
        self.lists.pop((issuer, listing_id), None)

    def _part(self, about, name):
        return "object" in about and name in (about["object"], *self.files.get(about["object"], ()))

    def agree(self, name, objects):
        """MSH-021. The operator agreed to keep this file, or the node needs these objects for a book, feed or parcel."""
        self.files[name] = tuple(objects)

    def take_object(self, name, at):
        """MSH-021. The result for one offered object that is no record."""
        wanted = any(self._part({"object": file}, name) for file in self.files) and not self.refusal(lambda about: self._part(about, name), at)
        status = "refused" if not wanted else "known" if name in self.objects else "kept"
        self.objects |= {name} if wanted else set()
        return {"name": name, "status": status, "code": None if wanted else "NOT_WANTED", "known": None}

    def get(self, name, at):
        """MSH-021 and MSH-066. A refusal when the node does not return this object."""
        self.clear(at)
        if name in self.listed or name in self.objects:
            return
        x = self.met.get(name)
        reason = self.refusal(lambda about: concerns(about, x, name) if x else self._part(about, name), at)
        raise Refused("NOT_WANTED" if reason and reason["class"] != "child-abuse" else "NOT_HELD", "object")

    def report_finds(self, about, at):
        """What a report about this finds: whether the node holds it, the refusal that counts, and the issuers whose records it keeps out."""
        self.clear(at)
        within = lambda other: other == about or "issuer" in about and other == {"issuer": about["issuer"], "listing_id": None}
        holds = any(about.get("object") == n or "issuer" in about and concerns(about, x["record"]) for n, x in self.listed.items())
        holds |= about.get("object") in self.objects | {f for f in self.files if set(self.files[f]) & self.objects}
        met = [(n, x) for n, x in self.met.items() if about.get("object") == n or "issuer" in about and concerns(about, x, n)]
        reason = self.refusal(within, at)
        if not reason and not holds and met:
            name, x = met[0]
            reason = self.refusal(lambda other: concerns(other, x, name), at)
        return holds, reason, {about.get("issuer"), *(x["issuer"] for _, x in met)} - {None}

    def state_of(self, about, at, signer=None):
        """MSH-066 and MSH-067. The state for a new report about this: kept, refused or not-held. signer is an issuer that has shown who it is."""
        holds, reason, issuers = self.report_finds(about, at)
        if reason:
            return "refused" if reason["class"] != "child-abuse" or signer in issuers else "not-held"
        return "kept" if holds else "not-held"

    def shown(self, nonce, at):
        """MSH-068. Who has signed a question with this nonce within the last 300 seconds."""
        return next((who for (who, used), when in self.nonces.items() if used == nonce and 0 <= seconds(at) - when <= 300), None)

    def _older(self, delegation):
        """Whether a newer identity record ended this delegation."""
        newest = self.newest.get(delegation["identity"])
        kept = newest.get("extensions", {}).get("keep-delegations/1", []) if newest else []
        return newest and int(delegation["identity_sequence"]) < int(newest["sequence"]) and digest(delegation) not in kept

    def _signed(self, x, ended):
        """Whether the signer still has the right that the record needs. by names a delegation, and without it identity keys signed."""
        r = x["record"]
        if r["type"] in OF_IDENTITY:
            return r["type"] != "wwap.delegation" or not self._older(r)
        newest = self.newest.get(r.get("issuer"))
        if x["by"] or not newest:
            return (r.get("issuer"), x["by"]) not in ended
        return len({item["key_id"] for item in r["signatures"]} & {item["key_id"] for item in newest["keys"]}) >= newest["threshold"]

    def find(self, question, at):
        """MSH-017 to MSH-019 without near. with has the names of the records that the answer brings."""
        check_form(question, "wwap.find")
        need(question["mesh"] == self.mesh, "NOT_WANTED", "another mesh")
        if question["issuer"]:
            if self.id is not None:
                need(question["audience"] == self.id, "BINDING_MISMATCH", "another node")
            need(abs(seconds(at) - seconds(question["issued_at"])) <= 300 and (question["issuer"], question["nonce"]) not in self.nonces, "NOT_CURRENT", "time or nonce")
            self.nonces[question["issuer"], question["nonce"]] = seconds(at)
        self.clear(at)
        rule, wanted, start = question.get("extensions", {}).get("filter/1"), question["region"], resume(question, self.order)
        found = []
        for name, x in sorted(self.listed.items(), key=lambda pair: pair[1]["position"]):
            record = x["record"]
            if (wanted is not None and x["position"] > start and any(inside(k, wanted) for k in x["keys"]) and record["type"] in (question["types"] or [record["type"]])
                    and (rule is None or record["type"] == "wwap.listing" and matches(rule, record))):
                found.append((name, x))
        shown, room, sent = found[:question["limit"]], question["bytes"], []
        signers = {self.id} if question["sign"] and self.id else set()
        for name, x in shown:
            who = x["record"].get("issuer")
            room -= len(canonical(x["record"])) + (0 if who in signers else self.evidence.get(who, 0))
            if room < 0:
                break
            signers.add(who)
            sent.append(name)
        more = len(found) > len(shown)
        whole = "/0" if self.directory and listings_only(question) else self.own
        reasons = []
        for name, x in self.met.items():
            if wanted is not None and any(inside(k, wanted) for k in x["keys"]) and (not question["types"] or x["type"] in question["types"]):
                reason = self.refusal(lambda about: concerns(about, x, name), at)
                if reason and reason["class"] != "child-abuse":
                    reasons.append(reason)
        lists = [{"issuer": a, "listing_id": b} for a, b in sorted({pair for reason in reasons for pair in reason["lists"]})[:8]]
        said = {"extensions": {"left-out/1": {"count": str(len(reasons)), "lists": lists}}} if reasons else {}
        return {**said, "items": [{"name": name, "type": x["record"]["type"], "size": str(len(canonical(x["record"])))} for name, x in shown], "with": sent,
                "next": f"{self.order}.{shown[-1][1]['position'] if more else self.received}.{question_part(question)}", "more": more, "region": self.own, "covers": covers(whole, self.held_back, wanted)}


FOR_GOOD = "9999-12-31T23:59:59Z"
PUBLIC = OF_IDENTITY + OF_ISSUER + ("wwap.held", "wwap.witness") + BOOKS


def concerns(about, record, name=None):
    """MSH-066. When given a name, use only the information kept about a refused record."""
    place = slot(record) if name is None else record["slot"]
    if "object" in about:
        return about["object"] == (name or digest(record)) or record["type"] == "wwap.held" and about["object"] == place[3]
    if record.get("issuer") != about["issuer"]:
        return False
    if about["listing_id"] is None:
        return record["type"] in ("wwap.listing", "wwap.feed", "wwap.notice", "wwap.held")
    return record["type"] == "wwap.listing" and place[2] == about["listing_id"]


def covers(own, held_back, wanted):
    """MSH-019 and MSH-037. held_back are the parts that the node may not hold completely."""
    return wanted is not None and own is not None and inside(wanted, own) and not any(overlap(wanted, part) for part in held_back)


def check_put(body):
    """MSH-021. The names in the order of the results."""
    need(core.fits(body, "body.put"), "MALFORMED", "members of the body")
    books = [digest(r) for r in body["records"] if r.get("type") == "wwap.book"]
    beside = [r for r in body["records"] if r.get("type") == "wwap.book-consent" and r.get("book_record") in books or r.get("type") == "wwap.cosign" and r.get("statement") in ("stop", "rescue") and r.get("subject") in books]  # MSH-044
    need(1 <= len(body["records"]) + len(body["objects"]) - len(beside) <= MOST and len(beside) <= MOST_BESIDE, "MALFORMED", "number of objects")
    need(all(isinstance(r.get("type"), str) and type(r.get("version")) is int for r in body["records"]), "MALFORMED", "type or version")
    objects = [unb64(text) for text in body["objects"]]
    sizes = [len(canonical(r)) for r in body["records"]] + [len(o) for o in objects]
    need(max(sizes) <= PIECE and sum(sizes) <= MESSAGE, "TOO_LARGE", "objects")
    return [digest(r) for r in body["records"]] + [raw_digest(o) for o in objects]


def check_put_reply(body, reply):
    """MSH-021. One result for each object, in order."""
    need(core.fits(reply, "body.put-reply"), "MALFORMED", "members of the body")
    need([result["name"] for result in reply["results"]] == check_put(body), "BINDING_MISMATCH", "other objects")


def check_get(body, reply):
    need(core.fits(body, "body.get") and core.fits(reply, "body.get-reply"), "MALFORMED", "members of the body")
    need(body["name"] == reply["name"], "BINDING_MISMATCH", "another object")
    return check_name(reply["name"], unb64(reply["bytes"]))


def check_report(body, reply=None):
    """MSH-067. The members of a report, and of the answer to it."""
    need(core.fits(body, "body.report"), "MALFORMED", "members of the report")
    if reply is not None:
        need(core.fits(reply, "body.report-reply"), "MALFORMED", "members of the answer")
        need(reply["report_id"] == body["report_id"], "BINDING_MISMATCH", "answer to another report")


def check_found(question, body, holder, at):
    """What an asker checks in an answer, apart from the signatures. The names of the records that it uses."""
    need(core.fits(body, "body.find-reply"), "MALFORMED", "members of the body")
    found, wanted = check_form(body["record"], "wwap.found"), question["region"]
    need(found["issuer"] == holder and found["query"] == digest(question) and ("signatures" in found) == question["sign"], "BINDING_MISMATCH", "another question or node")
    need(len(found["items"]) <= question["limit"] and all(item["type"] in (question["types"] or [item["type"]]) for item in found["items"]), "BINDING_MISMATCH", "not asked for")
    need(wanted is not None or not found["covers"] and not found["items"], "BINDING_MISMATCH", "no region was asked for")
    rule = question.get("extensions", {}).get("filter/1")
    if rule is not None:
        need(all(item["type"] == "wwap.listing" for item in found["items"]), "BINDING_MISMATCH", "filter asks for listings")
    need(not found["covers"] or listings_only(question) or found["region"] is not None and inside(wanted, found["region"]), "BINDING_MISMATCH", "covers")
    need(found["next"].split(".")[2] == question_part(question), "BINDING_MISMATCH", "next")
    need(len(body["with"]) <= len(found["items"]), "BINDING_MISMATCH", "more records than listed")
    size = sum(len(canonical(r)) for r in body["with"])
    for records in body["evidence"].values():
        for record in records:
            if not question["sign"] or (record.get("identity") or digest(record)) != holder:
                size += len(canonical(record))
    need(size <= question["bytes"], "BINDING_MISMATCH", "more bytes than asked for")
    for item, record in zip(found["items"], body["with"]):
        check_form(record, item["type"])
        need((item["name"], item["size"]) == (digest(record), str(len(canonical(record)))), "BINDING_MISMATCH", "another record")
        need(rule is None or matches(rule, record), "BINDING_MISMATCH", "listing does not match the filter")
        need(record["type"] == "wwap.book-consent" or any(inside(key(*pair) + "/512", wanted) for pair in keys_of(record)), "BINDING_MISMATCH", "not under this key")
    return [digest(record) for record in body["with"] if seconds(at) < seconds(record.get("expires_at", FOR_GOOD))]


# 7 Joining
def expected(at, address, local=False):
    """MSH-026 and MSH-030. Whether the node record with these locators has the address of the connection, and the pins that count there."""
    here = [x for x in at if x["binding"] == "https" and (local or x["address"] == address)]
    return local or bool(here), [pin for x in here for pin in x["pins"]]


def prove(pins, shown, evidence, address, signed, answered):
    """MSH-009 and MSH-026. shown is the digest of the TLS key, and the others say whether points 1 and 2, the signature of point 3 and point 4 hold."""
    matched = shown in pins
    proven = evidence and address and answered and (matched or signed and not pins)
    return {"contact": proven, "private": proven and matched}


def node_state(on, contacts, own_record, read_back, confirmed=0):
    """MSH-027. read_back counts the covering nodes that returned the own record within 24 hours. A negative answered lies ahead of the clock and is set to the time that was confirmed so many seconds ago (MSH-031)."""
    live = [c for c in contacts if (c["answered"] if c["answered"] >= 0 else confirmed) < 1800]
    recent = [c for c in contacts if c["pin"] and (c["answered"] if c["answered"] >= 0 else confirmed) < DAY]
    tests = (("FEW_CONTACTS", sum(c["pin"] for c in live) >= 4), ("FEW_NETWORKS", len({c["group"] for c in recent}) >= 3), ("SINGLE_SOURCE", len({x for c in recent for x in c["sources"]}) >= 2),
             ("NOT_FINDABLE", not own_record or read_back >= 3))
    reasons = [name for name, passed in tests if on and not passed]
    return {"state": "off" if not on else "seeking" if not live else "linked" if reasons else "joined", "reasons": reasons}


class Known:
    """MSH-025 and MSH-028: the sources of every node, and the candidates in the order of naming."""

    def __init__(self):
        self.former = {}
        self.sources, self.first, self.waiting, self.filled = {}, {}, {}, Counter()
        self.at, self.brought, self.last = {}, {}, "near"

    def introduce(self, nodes, source, pack=False):
        """A person gives nodes with a card, a pack or by hand."""
        for name in nodes:
            if name not in self.sources:
                self._add(name, *self.former.get(name, ({source}, source)), "near" if pack else "person", True)
            if name in self.sources:
                self.sources[name].add(source)
            if name in self.waiting and not pack:
                self.waiting[name] = "person"

    def lose(self, name):
        """The contact loses its place. It is a candidate again when it is named, and keeps its sources."""
        self.former[name] = self.sources.pop(name), self.first.pop(name)

    def _origin(self, name, by):
        """The sources and the earliest source of a node that this contact names: its own ones when it is a former contact."""
        return self.former.get(name) or (set(self.sources.get(by, ())), self.first.get(by))

    def named(self, nodes, by):
        """A contact names nodes in near."""
        self.proven(by)
        for name in nodes:
            if name not in self.sources:
                self._add(name, *self._origin(name, by), "near")

    def record(self, nodes, by=None, group=None):
        """Verified node records with an address come from this contact or, without one, from anybody else in this address group."""
        if by:
            self.proven(by)
        for name in nodes:
            if name not in self.sources and (by or list(self.brought.values()).count(group) < 2):
                self._add(name, *self._origin(name, by), "record")
                if not by and name in self.waiting:
                    self.brought[name] = group
            elif self.waiting.get(name) == "near":
                self.waiting[name] = "record"

    def _add(self, name, sources, first, how, person=False):
        if (len(self.waiting) < 1024 or person) and self.filled[first] < 256:
            self.sources[name], self.first[name], self.waiting[name] = sources, first, how
            self.filled[first] += 1

    def named_at(self, name, at, person):
        """MSH-028. The addresses of this node in the order in which they are tried."""
        old = self.at.get(name, [])
        self.at[name] = [*dict.fromkeys(at + old if person else old + at)]
        return self.at[name]

    def proven(self, name):
        """The node is a contact and leaves the list."""
        if self.waiting.pop(name, None):
            self.filled[self.first[name]] -= 1
            self.brought.pop(name, None)

    def turn(self, drawn, proves, waits=(), no_place=(), busy=()):
        """The candidate that is tried now. drawn is a random order of names, and proves has the nodes that prove their identity. waits has those whose retry is not due, busy those that answer BUSY and stay in the list, and no_place those for which MSH-032 has no place or whose host may not be tried."""
        for name in [n for n, how in self.waiting.items() if how == "person" and n not in waits and n not in no_place]:
            if name in proves:
                self.proven(name)
            return name
        while True:
            ready = {how: [n for n, x in self.waiting.items() if x == how and n not in waits] for how in ("record", "near")}
            if not ready["record"] + ready["near"]:
                return None
            how = "record" if ready["record"] and (self.last == "near" or not ready["near"]) else "near"
            name = min(ready["record"], key=drawn.index) if how == "record" else ready["near"][0]
            self.last = how
            if name in busy and name not in no_place:
                return name
            self.proven(name)
            if name not in proves or name in no_place:
                del self.sources[name], self.first[name]
            if name not in no_place:
                return name


class Attempts:
    """MSH-028. Connections to hosts, other than those to a contact at its proven address. address is the resolved one, name the one in the record, with its name, port and path, and node the identity that was named."""

    def __init__(self):
        self.past, self.proofs, self.busy = {}, {}, Counter()

    def try_host(self, address, at, source=None, opened=False, given=None, name=None, node=None):
        """source and opened are those of allowed. given is the instant at which a person gave this address or last asked for it."""
        now, there = seconds(at), host(address)
        proofs = self.proofs.setdefault(there, {})
        if given and now - seconds(given) < DAY or node and (name, node) in proofs:
            return  # the row for retries holds, or this node was proved at this address
        need(given or allowed(address, source, opened), "NOT_WANTED", "a host inside")
        recent = [a for a in self.past.get(there, []) if a["at"] > now - DAY]
        same = [a["at"] for a in recent if a["name"] == name]
        need(len(same) < 3 and (not same or now - same[-1] >= 600), "BUSY", "too many attempts at one address")
        proved = {node for (_, node), t in proofs.items() if t > now - DAY}
        need(sum(a["open"] and now - a["at"] < 600 for a in recent) < 4 and len(recent) < min(5 + 3 * len(proved), 32), "BUSY", "too many attempts at one host")
        self.past[there] = recent + [{"at": now, "name": name, "node": node, "open": True}]

    def asks_signed(self, address, at, name=None, node=None, **given):
        """The signed question of MSH-026 follows an answer to the attempt that is open for this node. At the same host it belongs to this attempt, and at another one it is an attempt of its own."""
        last = self._last(address, name, node)
        if not (last and last["open"]):
            self.try_host(address, at, name=name, node=node, **given)

    def _last(self, address, name, node):
        """The last counted attempt at this address for this node, or None. One to a node that was proved there is not counted, and its end changes nothing for the others."""
        return next((a for a in reversed(self.past.get(host(address), [])) if (a["name"], a["node"]) == (name, node)), None)

    def failed(self, address, name=None, node=None):
        """The last attempt at this address ended without a proof."""
        last = self._last(address, name, node)
        if last:
            last["open"] = False

    def proved(self, address, name=None, node=None, at=None):
        """The other side proved the identity that was named, so the last attempt did not fail. Without at the instant is that of the attempt."""
        last = self._last(address, name, node)
        if last:
            self.past[host(address)].remove(last)
        if at or last:
            self.proofs[host(address)][name, node] = seconds(at) if at else last["at"]
        self.busy[host(address), name] = 0

    def answers_busy(self, address, retry_after_seconds=None, name=None, node=None):
        """The other side answered BUSY, so the last attempt did not fail. The shortest and the longest wait until it is asked again."""
        last, here = self._last(address, name, node), (host(address), name)
        if last:
            self.past[host(address)].remove(last)
        self.busy[here] += 1
        return {"wait": [0, longest_wait(self.busy[here])] if retry_after_seconds is None else [retry_after_seconds] * 2}


def begins(attempts):
    """MSH-028. The second in which each attempt begins, in the order of waiting. Of each one the seconds after its beginning are given in which the first byte comes, or null, and in which the other side has answered as a node or the attempt ends."""
    busy, out = [0] * 8, []
    for first, end in attempts:
        place = busy.index(min(busy))
        out.append(busy[place])
        busy[place] += end if first is not None and first <= 1 else min(end, 1)
    return out


def attempt_ends(heard, wait=0, error=None):
    """MSH-028. The second in which an attempt ends that brings no complete answer. heard has the seconds in which bytes came, wait is that of the question, and error the second of an error."""
    if error is not None:
        return min(error, attempt_ends([second for second in heard if second < error], wait))
    last = 0
    for second in sorted(heard):
        if second < min(last + 10 + wait, 600):
            last = second
    return min(last + 10 + wait, 600)


def longest_wait(failures):
    """MSH-028. The limit in seconds before a contact is tried again."""
    return min(3600, 30 * 2 ** (failures - 1))


def tries_again(drawn_wait, passed, it_connects, network_returned=False, live=1):
    """MSH-028. Whether the wait for a contact, or for an address that a person gave, is over. Both are in seconds. live is the number of live contacts when the node's own network returns."""
    return it_connects or network_returned and live == 0 or passed >= drawn_wait


class Clock:
    """MSH-031. wall is the wall clock and forward the one that only runs forward, both in seconds. It begins with a start, and stored is null at the first one."""

    def __init__(self, stored, wall, forward):
        self.stored, self.wall, self.offset = wall if stored is None else stored, wall, wall - forward
        self.doubt = wall > self.stored + DAY
        self.answers = {}
        self.see(wall, forward)

    def heard_from(self, name, as_of, wall, forward):
        """An answer of a contact arrives. Only its last one counts."""
        self.answers[name] = as_of, wall - forward, forward

    def _recent(self, wall, forward):
        """The clocks of the recent contacts now, without those from before the wall clock moved against the other one."""
        return [as_of + forward - then for as_of, offset, then in self.answers.values() if forward - then < DAY and abs(wall - forward - offset) <= 300]

    def see(self, wall, forward, contacts=(), others=()):
        """contacts has the clocks of recent contacts now, beside those that heard_from knows, and others as_of of the other nodes that answered."""
        contacts = [*contacts, *self._recent(wall, forward)]
        self.doubt |= wall < self.stored - 300 or abs(wall - forward - self.offset) > 300
        self.wall, self.offset = wall, wall - forward
        if wall > self.stored and 2 * sum(abs(wall - c) <= 300 for c in contacts) > len(contacts):
            self.doubt = False
        if not self.doubt:
            self.stored = max(self.stored, wall)
        clocks = contacts or others
        apart = 2 * sum(abs(wall - c) > 300 for c in clocks) > len(clocks)
        return {"tell": self.doubt or apart, "sign": self._signs(), "delete": not self.doubt and not apart}

    def _signs(self):
        return not self.doubt and self.wall >= self.stored

    def confirm(self):
        """The operator says that the wall clock is right."""
        self.doubt, self.stored = False, self.wall

    def answer(self, sign):
        """The as_of of an answer, or BUSY for a question that wants a signed one."""
        need(self._signs() or not sign, "BUSY", "the clock is in doubt")
        return self.wall


# 8 Lookup, publishing and repair
def list_of(own, have):
    """MSH-032. The number i of the neighbour region, or own for the list of the own region."""
    return "own" if own is None or have is None or overlap(own, have) else shared(own, have)


def places(own, i):
    return 32 if own is None else 48 if i == "own" else 16


def add_contact(own, contacts, new):
    """MSH-032. The contacts after this one was proven. since is the instant from which a contact is known, in any unit."""
    mine = list_of(own, new["region"])
    old = next((item for item in contacts if item["id"] == new["id"]), None)
    if old is not None:
        new = dict(new, since=min(old["since"], new["since"]))
        if list_of(own, old["region"]) == mine and old["group"] == new["group"]:
            return [new if item is old else item for item in contacts]
        contacts = [item for item in contacts if item is not old]
    same = [c for c in contacts if list_of(own, c["region"]) == mine]
    if not few_groups(contacts) and sum(c["group"] == new["group"] for c in same) >= 2:
        return contacts
    if len(same) >= places(own, mine):
        above = [] if few_groups(contacts) else [c for c in same if c in sorted((x for x in same if x["group"] == c["group"]), key=lambda x: x["since"])[2:]]
        nowhere = [c for c in same if c["region"] is None and new["region"] is not None]
        younger = [c for c in same if c["since"] > new["since"]]
        if not above + nowhere + younger:
            return contacts
        last = max(above or nowhere or younger, key=lambda c: c["since"])
        contacts = [c for c in contacts if c is not last]
    return contacts + [new]


def forgotten(durations):
    """MSH-029. Durations from first proof to last answer, in order of departure."""
    earlier = range(max(0, len(durations) - 512))
    keep = sorted(earlier, key=lambda n: (durations[n], n), reverse=True)[:512]
    return sorted(set(earlier) - set(keep))


def loses_place(questions, others):
    """MSH-032. questions has the second of each question and what came: an answer, an error code, or null for nothing that is well-formed. others has the seconds in which another contact answered."""
    failed = []
    for second, reply in questions:
        failed = failed + [second] if reply is None else []
        if len(failed) >= 3 and second - failed[0] >= 600 and any(failed[-2] < x < second for x in others):
            return True
    return False


def lookup(wanted, bits, starts, network, most=None, proven={}, own=None):
    """MSH-033. network tells for each node the region under which others name it, the one that its own answer states if that is another, its group, the one in which it was reached if that is another, near, whether it answers, whether covers is true, and the revision that it has. most is the number of listings that end a lookup for a topic. A name in near can have an address after @, and without one it means the same address everywhere. answers is true, false or the only address at which the node answers, proven has the proven addresses of contacts, and own is the revision that the asking node holds itself."""
    paths = [[{"names": [name], "used": 0}] for name in starts[:8]]
    asked, groups, each, fits, best, quiet, listings, others, leave_out = [], Counter(), 2, [], None, 0, 0, 0, 0
    arrived = [False] * len(paths)  # whether the path has reached a fitting node that covers the key

    silent = {}  # the address at which a node did not answer

    def open_(entry):
        """Whether the node can be asked at this address, for the first time or once more."""
        name, _, address = entry.partition("@")
        return name not in asked or name in silent and asked.count(name) < 2 and address != silent[name]

    def choose(answers):
        pick = None
        for answer in answers:
            for entry in answer["names"]:
                node = network[entry.split("@")[0]]
                if not open_(entry) or groups[node["group"]] >= each:
                    continue
                rank = level(node["region"], wanted, bits)
                order = (rank, -answer["used"] if rank[0] == 513 else 0)
                if pick is None or order > pick[0]:
                    pick = order, entry, answer
        return pick

    def reached(name):
        """The address group of a node that answered."""
        return network[name].get("reached", network[name]["group"])

    def left(names=None):
        return [n.split("@")[0] for answers in (paths if names is None else names) for a in answers for n in a["names"] if open_(n)]

    def ready():
        where = {reached(n) for n in fits}
        wide = len(where) >= 8 or not any(fitting(network[n]["region"], wanted, bits) and network[n]["group"] not in where for n in left())
        return len(fits) >= 8 and wide and (listings >= most if most else best is not None and quiet >= 8)

    def done():
        return ready() and (bool(most) or all(arrived) or len(asked) >= 32)

    end = None
    while not end:
        moved = False
        for i, answers in enumerate(paths):
            if end or not most and arrived[i] and ready():
                continue  # this path rests
            pick = choose(answers)
            if not pick:
                continue
            _, entry, answer = pick
            name, _, address = entry.partition("@")
            address = proven.get(name, address) if name not in asked else address
            node, moved = network[name], True
            answer["used"] += 1
            asked.append(name)
            groups[node["group"]] += 1
            silent[name] = address
            if node.get("answers", True) in (True, address):
                del silent[name]
                groups[node["group"]] -= 1
                groups[reached(name)] += 1
                quiet += 1
                if fitting(node.get("states", node["region"]), wanted, bits) and node.get("covers", True):
                    fits.append(name)
                    arrived[i] = True
                else:
                    others += 1
                if node.get("revision") is not None and (best is None or node["revision"] > best):
                    best, quiet = node["revision"], 0
                listings += node.get("listings", 0)
                leave_out += node.get("leaves_out", False)
                answers.append({"names": node.get("near", []), "used": 0})
            end = "done" if done() else "64 asked" if len(asked) == 64 else None
        if not moved and not end:
            more = [name for name in starts if name not in asked]
            if left([p for i, p in enumerate(paths) if most or not arrived[i]] if ready() else None):
                each += 1
            elif not fits and not others and more:
                for i, name in enumerate(more[:8]):
                    paths[i].append({"names": [name], "used": 0})
            else:
                end = "done" if ready() else "nobody left"
    return {"asked": asked, "end": end, "covering": len(fits), "groups": len({reached(n) for n in fits}), "others": others, "revision": max((r for r in (best, own) if r is not None), default=None),
            **({"leave_out": leave_out} if leave_out else {})}


def publish(wanted, bits, nodes):
    """MSH-035. To which of the nodes that answered a lookup of the key wanted a record is offered, and how many copies are known then. nodes are in the order of their answers, returned tells whether one returned this record, and status is what it answers to an offer. kept_before tells how many seconds ago the node last offered it this revision, when it answered kept or known then, and refused_before the same when it answered NOT_WANTED and no objection has ended the refusal. bits are the reference bits."""
    ranked = sorted(nodes, key=lambda n: level(n["region"], wanted, bits), reverse=True)
    covering = [n for n in ranked if n["region"] is not None and inside(wanted, n["region"])]
    offered, good, few = [], [], sum(n["returned"] for n in nodes) < 4
    passed_over = [n for n in nodes if not n["returned"] and "kept_before" in n]
    for n in covering + [n for n in ranked if n not in covering]:
        full = len(good) >= 8 and (n not in covering or len(set(good)) >= 4 or n["group"] in good)
        if not n["returned"] and not full and (n not in passed_over or few or n["kept_before"] >= DAY) and n.get("refused_before", DAY) >= DAY:
            offered.append(n["id"])
        if not full and n not in passed_over and (n["returned"] or n["id"] in offered and n["status"] in ("kept", "known")):
            good.append(n["group"])
    return {"offered": offered, "known_copies": sum(n["returned"] or n["id"] in offered and n not in passed_over and n["status"] in ("kept", "known") for n in nodes)}


def offer_together(own, receiver, refuses=(), left=PIECE, passed_over=(), wanted=None):
    """MSH-035. What one offer to a node with the region receiver carries, and the known copies afterwards. own are the own records with their sizes and the known copies of each key, first the one that is published, which is always sent. refuses names those that the node does not keep, passed_over those that it does not get again yet, and left is what MSH-036 still allows in this action. wanted is the key that was looked up, without it the only key of the first record."""
    wanted = wanted or next(iter(own[0]["copies"]))
    offered, size, copies = [], 0, Counter()
    for r in own:
        if r is own[0] or receiver and any(inside(k, receiver) for k in r["copies"]) and r["id"] not in passed_over and len(offered) < 16 and size + r["size"] <= left:
            offered.append(r["id"])
            size += r["size"]
        for k, known in r["copies"].items():
            copies[k] = known + (r["id"] in offered and r["id"] not in refuses and (k == wanted or inside(k, receiver)))
    return {"offered": offered, "copies": dict(copies)}


def publish_after(passed, withdrawn):
    """MSH-035. The seconds until a change of a slot starts an action of its own, whatever the timer says. passed counts from the last one that did."""
    return 0 if withdrawn else max(0, 600 - passed)


def signs_next(life, withdrawn, delegation=None):
    """MSH-035. Between which seconds after issued_at the issuer signs the next revision, or null for never. delegation is the number of seconds until the end of the one that signed the record, if any."""
    life = life if delegation is None else min(life, delegation)
    return None if withdrawn else [life // 4, life // 2]


def wait_after(again):
    """MSH-035 and MSH-036. The seconds of the wait after so many turns: 1, 2 and 4 hours, and then always 8. again tells for each turn whether the waits begin again after it."""
    since = again[::-1].index(True) if True in again else len(again) - 1
    return HOUR * min(2 ** since, 8)


def reads_back_after(returned):
    """MSH-035. The seconds until a key is read back. returned has the number of nodes that returned the record at each reading since it was published."""
    return wait_after([count < 8 for count in returned]) if returned else 900


def looks_again(copies, then, now, passed):
    """MSH-035. Whether a key with so many known copies is due before its time. then are the contacts at its last lookup, now the present ones, and passed the seconds since the last lookup of this key that this rule caused, or null."""
    return copies < 4 and not set(now) <= set(then) and (passed is None or passed >= CONTACT_GAP)


def next_key(waiting, due, now):
    """MSH-036, task 1. waiting are the keys that were not published since a change, and due tells when each of the others is read back. None: the task has no work."""
    ready = [name for name in due if due[name] <= now]
    return waiting[0] if waiting else min(ready, key=due.get) if ready else None


def old_keys(before, now):
    """MSH-035. The keys at which the issuer still looks for the earlier revision."""
    return [pair for pair in keys_of(before) if pair not in keys_of(now)]


def copy_source(own, contacts, last):
    """MSH-036. The next contact from which a node copies after the one with this name, and the region for which it asks. wait has the seconds until the wait of a contact is over."""
    mine = [c for c in contacts if c["region"] is not None and overlap(own, c["region"])]
    place = [c["id"] for c in mine].index(last) + 1 if last else 0
    c = next((c for c in mine[place:] + mine[:place] if c.get("wait", 0) <= 0), None)
    return (c["id"], _smaller(own, c["region"])) if c else (None, None)


def _smaller(a, b):
    return max(a, b, key=lambda text: region(text)[1])


def copies_after(brought):
    """MSH-036, task 2. Copy wait alone, independent of the contact wait under MSH-028."""
    if not brought or brought[-1] in ("more", "interrupted"):
        return 0
    return wait_after([what != "nothing" for what in brought if what != "interrupted"])


def checks_after(checks):
    """MSH-036, task 3. The seconds until a neighbour region has its turn again. checks has for each check how many contacts there were gone, and the count."""
    return wait_after([gone > 0 or count < 12 for gone, count in checks]) if checks else 0


def ask_contact(own, contacts, alone=False):
    """MSH-036, task 6. The contact that is asked, or None, and the region in the question, or None when it asks only for near. heard has the seconds since the last answer of a contact, and retry those until the wait of MSH-028 is over, for one that failed. unanswered has the questions since its last answer, whether they failed or brought an error code. alone tells that the node has no live contact: nobody is asked again before all were asked."""
    over, rest = [c for c in contacts if c.get("retry", 1) <= 0], [c for c in contacts if "retry" not in c]
    silent = all(c["heard"] >= 240 for c in contacts) or sum(c["heard"] < 1800 for c in contacts) < 5
    c = over[0] if over else max(rest, key=lambda c: c["heard"]) if rest and silent else None
    if alone:
        c = min(over + rest, key=lambda c: (c.get("unanswered", 0), c["heard"]), default=None)
    if c is None or own is None or c["region"] is None:
        return c and c["id"], None
    i = list_of(own, c["region"])
    return c["id"], _smaller(own, c["region"]) if i == "own" else neighbour(own, i)


def tries(candidates, former, passed):
    """MSH-036, task 6. Whom the node tries. candidates and former are the numbers of candidates and former contacts, and passed the seconds since it last tried a former contact here."""
    return "former contact" if former and passed >= HOUR else "candidate" if candidates else None


def copies_notices(since, others_wait):
    """MSH-037. Whether this copying action asks for notices. since is the number of copying actions after the last one that did."""
    return since >= 9 or not others_wait


def next_task(last, work, live, actions, new=False, first=False):
    """MSH-036. last is the number of the last task, work the tasks that have work, and actions how many were done with fewer than 4 live contacts. A new node publishes the key that fewest gives. first is at_once."""
    if live < 4 and actions % 2 == 0 and not first:
        return "candidate"
    if not live:
        return "contact"
    if new:
        return "fewest copies"
    return min(work, key=lambda n: (n - last - 1) % 6) if work else None


def is_new(actions, before, live, copies, before_card=None):
    """MSH-036. actions is how many the node began with a live contact since the start, before how many seconds before the start each one of its 12 was, live how many live contacts it has, copies the known copies of each of its keys, and before_card how many of the actions were begun when a person last gave a card, if that was since the start."""
    done = actions + sum(passed < HOUR for passed in before) if before_card is None else actions - before_card
    return done < 12 and 0 < live and (live < 4 or min(copies.values(), default=4) < 4)


def at_once(new, actions, copies):
    """MSH-036. Whether the next turn comes at once and publishes. actions and copies are those of is_new."""
    return new and actions == 0 and min(copies.values(), default=4) < 4


def fewest(keys):
    """MSH-036. The key that a new node publishes. keys has the known copies and the refusals of each key."""
    return min(keys, key=lambda name: sum(keys[name]))


def first_offers(first, key_, met, found, chooses=False):
    """MSH-035, MSH-036 and MSH-038, with fewer than 8 nodes. Who gets an offer before the lookup in the first turn after a start, and who gets one after it. met are the live contacts and found the nodes that answered the lookup."""
    before = [c for c in met if first and (c["region"] is None or inside(key_, c["region"]))]
    took = {c["id"] for c in before if c["status"] in ("kept", "known")}
    return {"before_the_lookup": sorted(c["id"] for c in before), "after_the_lookup": [n["id"] for n in found if chooses or not n["returned"] and n["id"] not in took]}  # nobody has the revision signed after the choice


def only_by_timer(off):
    """MSH-036. Whether a node that starts proves contacts and publishes only at the turns of its timer. off is how many seconds ago it ran last, or null at its first start."""
    return off is not None and off < HOUR


def wait_range(live, moved, new, leaves=False, first=False):
    """MSH-036. The shortest and the longest wait after an action that moved so many bytes, and none while the node leaves (MSH-053). first is at_once."""
    if leaves or first:
        return [0, 0]
    limit = PIECE if live >= 4 else 65536
    low, high = (1, 3) if new else (30, 90) if live >= 4 else (5, 15)
    return [low * max(moved, limit) // limit, high * max(moved, limit) // limit]


class Coverage:
    """MSH-037 and MSH-064. What a node may answer with covers true. Instants are in seconds. It begins with a store that is complete."""

    def __init__(self, own):
        self.own, self.parts, self.live, self.last, self.room = own, [], None, None, 0
        self.awaiting_confirmation = False

    def store_full(self, at):
        """The node stops copying."""
        self.hold_back(self.own, at)
        self.room = None

    def store_has_room(self, at):
        self.room = at

    def hold_back(self, part, at):
        """From now on the node may not hold this part completely."""
        if part == self.own:
            self.parts.clear()
        self.parts.append({"part": part, "since": at, "copying": set(), "copied": False})

    def widen(self, wider, at):
        """New is what the wider region has and the old one does not."""
        for i in range(region(wider)[1], region(self.own)[1]):
            self.hold_back(neighbour(self.own, i), at)
        self.own = wider

    def _alone(self, at):
        if self.last is not None and at - self.last > DAY:
            self.hold_back(self.own, self.last + DAY)
            self.last = self.live = None

    def contact(self, at):
        """A contact answers."""
        self._alone(at)
        self._answered(at)

    def _answered(self, at):
        if self.last is None or at - self.last >= 1800:
            self.live = at
        self.last = at
        self._end(at)

    def _end(self, at):
        self.parts = [p for p in self.parts if self.room is None or at - max(p["since"], self.live, self.room) < DAY or p["copying"] and not p["copied"]]

    def copied(self, wanted, node, covers, more, at):
        """The live contact node answered a question about this region while the node copies."""
        self._alone(at)
        for p in self.parts:
            if covers and inside(p["part"], wanted):
                p["copying"].add(node)
                p["copied"] |= not more
        self._answered(at)

    def loses(self, node):
        """The contact is no longer live."""
        for p in self.parts:
            p["copying"].discard(node)

    def own_record(self, revision, remembered, at):
        """MSH-064. A record of its own that is newer than what it remembers."""
        if revision > remembered and not self.awaiting_confirmation:
            self.hold_back(self.own, at)
            self.awaiting_confirmation = True
        return {"tell": revision > remembered, "sign": not self.awaiting_confirmation}

    def answer(self, wanted, at):
        self._alone(at)
        return covers(self.own, [p["part"] for p in self.parts], wanted)


def check_neighbour(own, i, contacts, candidates, low, records=0, room=0):
    """MSH-038. candidates is the number of those left to try in N(i), and low how many checks in a row before this one counted fewer than 4. records is region_size, and room the space that the operator allows."""
    there, bits, count = neighbour(own, i), region(own)[1], Counter()
    for c in contacts:
        if c["region"] and (inside(c["region"], there) or fitting(c["region"], there, bits)):
            count[c["group"]] += 1
    n = sum(count.values()) if few_groups(contacts) else sum(min(2, x) for x in count.values())
    low = low + 1 if n < 4 else 0
    widens = records << bits - i <= room and (n < 12 and not candidates or low >= 3)
    return {"count": n, "low": low, "region": cut(own, i) if widens else own}


def next_neighbour(own, checked, passed={}, waits={}, soon=()):
    """MSH-036 and MSH-038. The next neighbour region of a round, the nearest one first, or None when none is left or due. checked has those that had their turn in it, also when the own region was another one, passed the seconds since the last check of each, waits its wait, and soon those whose count was below 4 or in which a contact lost its place since then."""
    due = lambda there: there not in passed or passed[there] >= (REGION_GAP if there in soon else max(REGION_GAP, waits.get(there, 0)))
    return next((there for there in (neighbour(own, i) for i in reversed(range(region(own)[1]))) if there not in checked and due(there)), None)


def region_size(own, records):
    """MSH-038. The space of the records with a key in the region. Only these count for the limit of the operator and for the doubling."""
    return sum(r["size"] for r in records if any(inside(k, own) for k in r["keys"]))


def make_room(own, records, room):
    """MSH-037 and MSH-038. The records that leave until the others fit, and whether the node stops copying because that is not enough. Records of others without a key in the region go first. Which of these is first is free, here the order given. mine: the node issued the record."""
    size, leave = sum(r["size"] for r in records), []
    for r in records:
        if size > room and not r.get("mine") and not region_size(own, [r]):
            leave.append(r["id"])
            size -= r["size"]
    return {"leave": leave, "stops_copying": size > room}


def takes(own, records, room, offered):
    """MSH-038. The answer to an offered record, and the records that leave for it. replaces is the earlier revision in its slot, if the store has it, and evidence the size of its evidence that the store does not have."""
    others = [r for r in records if r["id"] != offered.get("replaces")]
    foreign = "replaces" not in offered and not region_size(own, [offered])
    made = make_room(own, others, room - offered["size"] - offered.get("evidence", 0))
    if made["stops_copying"] or foreign and made["leave"]:
        return {"answer": "BUSY", "leave": []}
    return {"answer": "kept", "leave": made["leave"]}


def narrow(own, contacts, drawn=0, records=1, room=0):
    """MSH-038. The region after narrowing by one bit, or the same one. records is region_size, and room the space that the operator allows. Without both the region needs more than that. drawn is 0 or 1, for halves with equally many nodes."""
    if records <= room:
        return own
    value, bits = region(own)
    mine = [c["region"] for c in contacts if c["region"] and overlap(own, c["region"]) and region(c["region"])[1] >= bits - 2]
    if len(mine) <= 32:
        return own
    halves = [region_text(2 * value + side, bits + 1) for side in (drawn, 1 - drawn)]
    return min(halves, key=lambda half: sum(inside(r, half) for r in mine))


def first_region(known, regions, drawn):
    """MSH-038. The region of a new node that knows so many nodes. drawn is a random key."""
    return "/0" if known < 32 else cut(drawn, reference_bits(None, regions))


def keep(offered, room, own_key=False):
    """MSH-039. The slots of one type that a holder lists for one key. offered are the offers in the order of their arrival, group is the address group that brought each one, and drawn gives the order in the local draw. by_the_issuer marks a notice by the issuer of its subject, when the holder has the subject."""
    held = {}  # the slot held longest comes first

    def leaving():
        can = {slot: x for slot, x in held.items() if not x.get("by_the_issuer")}
        brought = Counter(group for x in can.values() for group in x["groups"])
        counts_for = {slot: min(sorted(x["groups"]), key=brought.get) for slot, x in can.items()}
        count = Counter(counts_for.values())
        most = [slot for slot in can if count[counts_for[slot]] == max(count.values())]
        return max(most[len(most) // 2:], key=lambda slot: held[slot]["drawn"])

    for item in offered:
        slot = item["slot"]
        if slot in held:  # a further copy, or the other record of a contradiction
            held[slot]["groups"].add(item["group"])
        elif own_key or sum(x["issuer"] == item["issuer"] for x in held.values()) < 16:
            held[slot] = {**item, "groups": {item["group"]}}
            if len(held) > room:
                del held[leaving()]
    return list(held)


def promoted(before, record):
    """LDG-059. The standby member that takes the place of one member when nothing else changes, as a set, or an empty set."""
    out, came = set(before["members"]) - set(record["members"]), set(record["members"]) - set(before["members"])
    if len(out) != 1 or len(came) != 1 or not came <= set(before["standby"] or ()) or any(before[m] != record[m] for m in SAME):
        return set()
    writers = [min(came) if x in out else x for x in before["writers"]]
    return came if record["standby"] == [x for x in before["standby"] if x not in came] and record["writers"] == list(dict.fromkeys(writers)) else set()


SAME = ("quorum", "standby_quorum", "ledger_version", "gather_seconds", "pulse_seconds", "silent_seconds", "keep_seconds", "replace_seconds", "rescue_seconds", "rules")


def check_later_term(before, record, consents, statements):
    """MSH-044. Whether what came with the book record of a later term is what LDG-020, LDG-059 or LDG-061 asks for. LDG-020 also asks for more, which a holder cannot see."""
    mine, rescue = digest(record), record["rescue"]
    agreed = {record["issuer"]} | {c["issuer"] for c in consents if c["book_record"] == mine}
    named = {*record["writers"], *record["members"], *(record["standby"] or ())}
    if rescue is None:
        return need(len(agreed & set(before["members"])) >= before["quorum"] and agreed >= (promoted(before, record) or named), "EVIDENCE_MISSING", "consents")
    old = set(rescue["old_members"])
    need(before["standby"] and named <= {*before["writers"], *before["members"], *before["standby"]} and old <= set(before["members"]) and len(old) > len(before["members"]) - before["quorum"],
         "NOT_AUTHORIZED", "no rescue of this term")
    said = lambda statement: {(c["epoch"], c["issuer"]) for c in statements if (c["statement"], c["subject"], c["term"], c["size"], c["root"]) == (statement, mine, before["term"], rescue["from"]["size"], rescue["from"]["root"])}
    rounds = Counter(epoch for epoch, who in said("rescue") if who in before["standby"])
    need(agreed >= named and {who for _, who in said("stop")} >= old and max(rounds.values(), default=0) >= before["standby_quorum"], "EVIDENCE_MISSING", "consents or statements")


def check_book_record(record, name, terms, consents=(), given=(), statements=()):
    """MSH-044. Whether a holder may list this record under the name of the book. terms has the book records that it lists, by digest, consents and statements came with a new one, and given are the consents that it lists."""
    kind = record["type"]
    if kind == "wwap.book" and record["term"] == "0":
        return need(digest(record) == name, "BINDING_MISMATCH", "another book")
    if kind == "wwap.book":
        need(len(terms) < 1024, "BUSY", "terms of one book")
        before = terms.get(record["previous"])
        need(before, "EVIDENCE_MISSING", "the record of the term before")
        need(record["book"] == name and int(record["term"]) == int(before["term"]) + 1, "BINDING_MISMATCH", "term")
        return check_later_term(before, record, consents, statements)
    if kind == "wwap.book-consent":
        about = terms.get(record["book_record"])
        need(about, "EVIDENCE_MISSING", "the record that it agrees to")
        people = {*about["writers"], *about["members"], *(about["standby"] or ()), *(terms[about["previous"]]["members"] if about["previous"] else ()), *([about["carried"]["keeper"]] if about["carried"] else ())}
        need(record["issuer"] in people, "NOT_AUTHORIZED", "a stranger")
        return need((record["issuer"], record["book_record"]) not in {(c["issuer"], c["book_record"]) for c in given}, "BUSY", "a second consent")
    need(record["book"] == name, "BINDING_MISMATCH", "another book")
    about = [r for r in terms.values() if r["term"] == record["term"]]  # more than one when a change was agreed and never entered
    need(about, "EVIDENCE_MISSING", "the book record of this term")
    part = "writers" if kind != "wwap.cosign" else "standby" if record["statement"] in ("rescue-seen", "rescue") else "members"
    need(any(record[core.SIGNER[kind]] in (r[part] or ()) for r in about), "NOT_AUTHORIZED", "not its part")


class Heads:
    """MSH-065. The covered checkpoints of one book that a holder keeps. Their signatures and cosigns count as checked."""

    def __init__(self):
        self.newest, self.open, self.proof, self.tiles = None, [], (), {}
        self.late, self.stopped, self.term = [], False, 0  # late: from a term that had ended, so they stop no later one. term: the newest one whose wwap.book record is listed
        self.rescues = {}  # by the term that a rescue ended: the wwap.book record after it and the history `from`

    def offer(self, head, group, at, tiles=()):
        """group is the address group from which it came."""
        self.bring(tiles)
        self.other()
        if digest(head) in self.listed():
            return "known"
        others = [g for _, g, _ in self.open]
        if self.newest is None:
            self.newest = head
        else:
            self.open.append((head, group, seconds(at)))
        self._connect()
        if self.stopped or head is self.newest or head in self.late:
            return "kept"
        need(any(x[0] is head for x in self.open), "NOT_CURRENT", "a later one is listed")
        if len(self.open) > len(others) and (group in others or len(others) >= 16):
            self.open.pop()
            raise Refused("BUSY", "unconnected checkpoints")
        return "kept"

    def bring(self, tiles):
        """Tiles that came with an offer, or that the holder fetched by name."""
        self.tiles.update({raw_digest(tile): tile for tile in tiles})
        self._connect()

    def other(self):
        """LDG-024. Every other new record of this book, such as a turn."""
        need(not self.stopped, "BOOK_CONFLICT", "this book has a proven fault")

    def begins(self, term):
        """The holder lists the wwap.book record of this term, so it knows the end of all earlier ones."""
        self.term = max(self.term, int(term))

    def rescued(self, record, start):
        """The holder lists a wwap.book record with which a rescue ended the term before. start is the history `from`."""
        first, _ = self.rescues.setdefault(int(record["term"]) - 1, (record, start))
        if digest(first) != digest(record):
            self.proof, self.stopped = self.proof or (first, record), True
        self.begins(record["term"])
        self._connect()

    def present(self):
        return ([self.newest] if self.newest else []) + [x[0] for x in self.open]

    def listed(self):
        return [digest(x) for x in self.present() + self.late]

    def hides(self, at):
        """Whether two checkpoints of one quorum are unconnected for 24 hours, because nobody returns the tiles."""
        return not self.stopped and any(seconds(at) - since >= DAY for _, _, since in self.open)

    def _connect(self):
        """Drop a checkpoint that another one continues, and stop at the first pair that contradicts."""
        for x in self.present() + self.late:  # LDG-024: what comes from a term that a rescue ended stops the later ones too
            record, start = self.rescues.get(int(x["term"]), (None, None))
            if record and (x in self.late or int(x["size"]) > int(start["size"]) or compare((int(x["size"]), x["root"]), (int(start["size"]), start["root"]), self.tiles) is False):
                self.proof, self.stopped = self.proof or (record, x), True
        for pair in [] if self.stopped else combinations(self.present(), 2):
            old, new = sorted(pair, key=lambda x: (int(x["size"]), int(x["term"]), int(x["epoch"]), x["issued_at"]))
            result = compare((int(old["size"]), old["root"]), (int(new["size"]), new["root"]), self.tiles)
            if result is False:
                self.begins(self.newest["term"])
                self.proof, late = self.proof or pair, [x for x in pair if int(x["term"]) < self.term and int(x["term"]) not in self.rescues]
                self.late, self.stopped = self.late + late, not late
                self.open = [x for x in self.open if x[0] not in late]
                if self.newest in late:
                    self.newest = max((x[0] for x in self.open), key=lambda x: (int(x["term"]), int(x["size"])), default=None)
                    self.open = [x for x in self.open if x[0] is not self.newest]
                return self._connect()
            if result:
                self.newest = new if self.newest in pair else self.newest
                self.open = [x for x in self.open if x[0] not in (old, self.newest)]
                return self._connect()


def unconnected(own, since, shown, tiles, at):
    """MSH-065. Whether the software of somebody who offered this checkpoint first at since tells its user, also when the holder answered BUSY. shown are the checkpoints that the holder lists."""
    pairs = [sorted((own, other), key=lambda x: int(x["size"])) for other in shown]
    connected = any(compare((int(old["size"]), old["root"]), (int(new["size"]), new["root"]), tiles) for old, new in pairs)
    return not connected and seconds(at) - seconds(since) >= DAY


# 9 Disconnected and delayed delivery
def first_parts(file):
    """The objects that a mailbox takes first for the file of a parcel, by name, with the number of rows below each: its root tile, or the only piece."""
    if file is None:
        return {}
    names, below = int(file["count"]), 1
    while names > MOST:
        names, below = (names + 15) // 16, below + 1
    return {file["root"]: below, **({file["name"]: 0} if file["count"] == "1" else {})}


class Mailbox:
    """MSH-045 and MSH-046 for the recipients in space, which gives the bytes that each one has."""

    def __init__(self, space):
        self.space, self.held, self.done, self.seen = space, {}, {}, {}
        self.following = dict.fromkeys(space, 0)

    def put(self, parcel, sender, at):
        """sender is the address group from which it came."""
        check_form(parcel, "wwap.parcel")
        now, name, size = seconds(at), digest(parcel), len(canonical(parcel))
        self._clear(now)
        need(now < seconds(parcel["expires_at"]) <= now + 30 * DAY + 300, "NOT_CURRENT", "period")
        need(parcel["to"] in self.space, "NOT_WANTED", "not served here")
        if name in self.seen:
            return "known"
        self._room(parcel["to"], sender, size)
        to = parcel["to"]
        self.held[name] = {"to": to, "wanted": first_parts(parcel["file"]), "parts": set(), "size": size,
                           "sender": sender, "record_bytes": size, "position": self.following[to]}
        self.following[to] += 1
        self.seen[name] = seconds(parcel["expires_at"])
        return "kept"

    def _room(self, to, sender, size):
        """Whether so many bytes more fit into the space of this recipient, and into the quarter of this address group."""
        space, mine = self.space[to], [x for x in (*self.held.values(), *self.done.values()) if x["to"] == to]
        need(sum(x["size"] for x in mine) + size <= space and 4 * (sum(x["size"] for x in mine if x["sender"] == sender) + size) <= space, "BUSY", "space")

    def find(self, wanted, asker, at):
        """asker is the identity that signed the question, or null."""
        self._clear(seconds(at))
        if wanted in {key("to", to) + "/512" for to in self.space}:
            need(asker and wanted == key("to", asker) + "/512", "NOT_AUTHORIZED", "only the recipient")
            return [name for name, x in self.held.items() if x["to"] == asker]
        return []

    def page(self, wanted, asker, at, start, limit, room):
        """MSH-019, MSH-022, MSH-046. Only the enclosed records count against room."""
        names = [n for n in self.find(wanted, asker, at) if self.held[n]["position"] >= start]
        listed, more = names[:limit], len(names) > limit
        enclosed = []
        for name in listed:
            room -= self.held[name]["record_bytes"]
            if room < 0:
                break
            enclosed.append(name)
        following = self.held[listed[-1]]["position"] + 1 if listed else start
        return {"items": listed, "with": enclosed, "more": more}, following

    def put_object(self, data, at):
        """A tile or piece of the file of a parcel, whoever brings it. A tile comes before those that it names."""
        self._clear(seconds(at))
        name = raw_digest(data)
        parcels = [x for x in self.held.values() if name in x["wanted"]]
        need(parcels, "NOT_WANTED", "it belongs to no parcel here")
        for x in parcels:
            if name not in x["parts"]:
                self._room(x["to"], x["sender"], len(data))
                x["size"] += len(data)
                x["parts"].add(name)
                if x["wanted"][name]:
                    x["wanted"].update({"shake256-512:" + data[i:i + 64].hex(): x["wanted"][name] - 1 for i in range(0, len(data), 64)})
                return "kept"
        return "known"

    def get(self, name):
        """MSH-021 is no way to a parcel, but to the tiles and pieces of its file."""
        need(any(name in x["parts"] for x in self.held.values()), "NOT_HELD", "whether a parcel exists")

    def delivered(self, record, at):
        """A wwap.held record with state delivered. The answer tells nobody whether the parcel was here."""
        check_form(record, "wwap.held")
        for name in list(self.held):
            if record["state"] == "delivered" and record["root"] == root([name]) and self.held[name]["to"] == record["issuer"]:
                self.done[name] = {**self.held.pop(name), "size": 200}  # only its name is left
        self._clear(seconds(at))
        return "kept"

    def _clear(self, now):
        self.seen = {name: end for name, end in self.seen.items() if now < end}
        self.held, self.done = ({name: x for name, x in some.items() if name in self.seen} for some in (self.held, self.done))


def read_pack(data):
    """MSH-049. Everything that the file shows without its signatures, up to the first damaged frame."""
    names, frames, state, code, fresh = [], 0, "unknown", None if data else "MALFORMED", []
    while data:
        try:
            need(len(data) >= 12 and data[:4] == core.FRAME["magic"] and data[4] == core.FRAME["version"], "MALFORMED", "header")
            size = int.from_bytes(data[8:12], "big")
            need(data[5] == PUT, "UNSUPPORTED_RECORD", "not a put request")
            need(size <= core.OPERATIONS[PUT]["max_body"], "TOO_LARGE", "frame")
            message = core.unframe(data[:12 + size])
            need(not message["response"], "MALFORMED", "a response")
            fresh = check_put(message["body"])
        except Refused as error:
            code = error.code
            break
        body, data, frames = message["body"], data[12 + size:], frames + 1
        held = body["records"][0] if len(fresh) == 1 and body["records"] else {}
        if held.get("type") == "wwap.held" and core.fits(held, "wwap.held") and held["of"]["kind"] == "set" and not data:
            state = "complete" if held["root"] == root(names) and held["count"] == str(len(names)) else "incomplete"
        else:
            names += fresh
    return {"frames": frames, "names": names, "state": state, "code": code}


PUT = 41


def pack(bodies):
    return b"".join(core.frame(PUT, body) for body in bodies)


def crc32c(data, poly=0x82f63b78, ones=0xffffffff):
    """With 0x8408 and 0xffff it is CRC-16 X-25, the other checksum of RFC 9171."""
    crc = ones
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = crc >> 1 ^ (poly if crc & 1 else 0)
    return crc ^ ones


def cbor(value):
    """The few kinds of RFC 8949 that a bundle needs, in their shortest form."""
    def head(kind, n):
        size = next((i for i, most in enumerate((24, 1 << 8, 1 << 16, 1 << 32)) if n < most), 4)
        return bytes([kind << 5 | (n if size == 0 else 23 + size)]) + (b"" if size == 0 else n.to_bytes(1 << size - 1, "big"))
    if isinstance(value, int):
        return head(0, value)
    if isinstance(value, bytes):
        return head(2, len(value)) + value
    if isinstance(value, str):
        return head(3, len(value.encode())) + value.encode()
    return head(4, len(value)) + b"".join(map(cbor, value))


def bundle(to, sender, created, number, lifetime, age, hops, payload):
    """MSH-051. created and lifetime are in milliseconds, and created counts from 2000-01-01T00:00:00Z."""
    def block(*fields):
        blank = cbor([*fields, bytes(4)])
        return blank[:-4] + crc32c(blank).to_bytes(4, "big")
    name = lambda identity: identity.replace(":", ".")
    return (b"\x9f" + block(7, 0, 2, [1, "//" + name(to) + "/msg"], [1, "//" + name(sender) + "/"], [1, 0], [created, number], lifetime)
            + block(7, 2, 0, 2, cbor(age)) + block(10, 3, 0, 2, cbor([32, hops])) + block(1, 1, 0, 2, payload) + b"\xff")


def read_cbor(data, at=0):
    """One value and the position after it. Only the kinds that a bundle has."""
    need(at < len(data), "MALFORMED", "cut")
    kind, n = data[at] >> 5, data[at] & 31
    at += 1
    if n == 31 and kind == 4:
        items = []
        while data[at:at + 1] != b"\xff":
            item, at = read_cbor(data, at)
            items.append(item)
        return items, at + 1
    need(kind in (0, 2, 3, 4) and n < 28, "MALFORMED", "kind of value")
    if n > 23:
        size = 1 << n - 24
        need(at + size <= len(data), "MALFORMED", "cut")
        n, at = int.from_bytes(data[at:at + size], "big"), at + size
        need(n > 23 and n >> 4 * size, "MALFORMED", "RFC 9171 section 4.1 asks for the shortest form")
    if kind == 0:
        return n, at
    if kind == 4:
        items = []
        for _ in range(n):
            item, at = read_cbor(data, at)
            items.append(item)
        return items, at
    need(at + n <= len(data), "MALFORMED", "cut")
    return (data[at:at + n] if kind == 2 else data[at:at + n].decode()), at + n


def bundle_blocks(data):
    """The blocks of a bundle, each checked against its CRC."""
    need(data[:1] == b"\x9f", "MALFORMED", "bundle")
    at, blocks = 1, []
    while data[at:at + 1] != b"\xff":
        block, end = read_cbor(data, at)
        need(isinstance(block, list) and len(block) > 4, "MALFORMED", "block")
        crc_type, fields = (block[3], 5) if blocks else (block[2], 10 if block[1] & 1 else 8)  # two more in a fragment
        need(crc_type in (0, 1, 2) and len(block) == fields + (crc_type > 0), "MALFORMED", "members of a block")
        blank = data[at:end - 2 * crc_type] + bytes(2 * crc_type)
        need(crc_type != 1 or crc32c(blank, 0x8408, 0xffff).to_bytes(2, "big") == block[-1], "MALFORMED", "checksum")
        need(crc_type != 2 or crc32c(blank).to_bytes(4, "big") == block[-1], "MALFORMED", "checksum")
        blocks.append(block)
        at = end
    need(at + 1 == len(data) and blocks[0][0] == 7 and blocks[-1][0] == 1, "MALFORMED", "order of blocks")
    need(blocks[0][2] or any(block[0] == 11 for block in blocks[1:]), "MALFORMED", "only BPSec takes the place of the first checksum")
    need(all(block[0] in (1, 6, 7, 10) or not block[2] & 4 for block in blocks[1:]), "MALFORMED", "an unknown block asks to delete the bundle")
    return blocks


def bundle_name(data):
    """MSH-048. By what a second copy is recognised. Anybody can write all of it but the digest of the payload."""
    blocks = bundle_blocks(data)
    return blocks[0][4], blocks[0][6], blocks[0][8:10] if blocks[0][1] & 1 else None, raw_digest(blocks[-1][4])


def open_bundle(fragments, me, at=None):
    """MSH-051. The names of what a bundle, or all its fragments, brings to this node. Other numbers, further blocks and missing ones are no fault. Without a trusted clock at is null."""
    bundles = [bundle_blocks(data) for data in fragments]
    for first, *others in bundles:
        need(first[3] == [1, "//" + me.replace(":", ".") + "/msg"], "BINDING_MISMATCH", "another node")
        ages, hops = ([read_cbor(block[4])[0] for block in others if block[0] == kind] for kind in (7, 10))
        need(not hops or hops[0][1] <= hops[0][0], "NOT_CURRENT", "hop limit")
        created = first[6][0]  # milliseconds after 2000-01-01T00:00:00Z, or zero without a clock
        age = 1000 * (seconds(at) - 946684800) - created if at and created else max(ages, default=0)
        need(age <= first[7], "NOT_CURRENT", "lifetime")
    return read_pack(whole_payload(bundles))["names"]


def whole_payload(bundles):
    """The payload of one bundle, or of all its fragments in any order."""
    first = bundles[0][0]
    if not first[1] & 1:
        return bundles[0][-1][4]
    need(all((b[0][4], b[0][6], b[0][9]) == (first[4], first[6], first[9]) for b in bundles), "BINDING_MISMATCH", "fragments of two bundles")
    payload = b""
    for blocks in sorted(bundles, key=lambda blocks: blocks[0][8]):
        need(blocks[0][8] <= len(payload), "EVIDENCE_MISSING", "a fragment")
        payload += blocks[-1][4][len(payload) - blocks[0][8]:]
    need(len(payload) == first[9], "EVIDENCE_MISSING", "the last fragment")
    return payload


# 10 Conduct of operators
def refusal_list(listing, data):
    """MSH-070. The entries of a refusal list. listing announces it, and is null for a file that somebody handed over in confidence."""
    if listing:
        file = check_form(listing, "wwap.listing").get("extensions", {}).get("refusal-list/1", "")
        need(file != "", "MALFORMED", "no refusal list")
        need(file == (pieces(data) if data else None), "BINDING_MISMATCH", "another file")
    need(len(data) <= LONGEST_LIST and (not data or data.endswith(b"\n")), "MALFORMED", "file")
    lines, entries = data.split(b"\n")[:-1], []
    need(ascending(lines), "MALFORMED", "order of the lines")
    for line in lines:
        entry = core.parse(line)
        need(canonical(entry) == line and core.fits(entry, "mesh.refusal"), "MALFORMED", "entry")
        need(not listing or entry["class"] not in IN_CONFIDENCE and seconds(entry["until"]) <= seconds(listing["issued_at"]) + 400 * DAY, "MALFORMED", "class or end")
        entries.append(entry)
    return entries


def report_to(objection, returned, answers):
    """MSH-067 and MSH-068. To which nodes a report goes. returned are those that returned the item, and answers has the codes that nodes gave to the put of its issuer."""
    return sorted(node for node, code in answers.items() if code == "NOT_WANTED") if objection else sorted(returned)


class Reports:
    """MSH-067 and MSH-068. The reports at a node with this store. acts_on has the classes for which the operator chose a refusal before the decision."""

    def __init__(self, store, room=256, acts_on=()):
        self.store, self.room, self.acts_on, self.stored, self.acted = store, room, acts_on, {}, set()

    def report(self, body, group, at):
        check_report(body)
        now, about, objection = seconds(at), body["about"], body["class"] == "objection"
        self.stored = {n: x for n, x in self.stored.items() if x["state"] == "received" or now < seconds(x["at"]) + 30 * DAY}
        x = self.stored.get(body["report_id"])
        if not x:
            state = self.store.state_of(about, at, self.store.shown(body["report_id"], at) if objection else None)
            if state != ("refused" if objection else "kept"):  # nothing that the operator has to decide
                return {"report_id": body["report_id"], "state": state, "at": at, "text": None}
            waiting = [y["group"] for y in self.stored.values() if y["state"] == "received"]
            need(len(waiting) < self.room and waiting.count(group) < self.room // 4, "BUSY", "undecided reports")
            x = self.stored[body["report_id"]] = {"body": body, "group": group, "state": "received", "at": at, "text": None}
            if body["class"] in self.acts_on and canonical(about) not in self.acted:
                self.acted.add(canonical(about))
                self.store.decide(about, at, until=(core.instant(at) + 7 * core.DAY).strftime("%Y-%m-%dT%H:%M:%SZ"), reason=body["class"])
        need(x["body"] == body, "BINDING_MISMATCH", "another report with this name")
        return {"report_id": body["report_id"], "state": x["state"], "at": x["at"], "text": x["text"]}

    def decided(self, about, refuse, at, text=None, reason=None):
        """The operator decides about everything that was reported on this subject."""
        self.store.end(about, at)
        if refuse:
            self.store.decide(about, at, reason=reason)
        elif self.store.report_finds(about, at)[1]:  # by a list, or as one of all listings of an issuer
            self.store.decide(about, at, keep=True)
        for x in self.stored.values():
            if x["body"]["about"] == about and x["state"] == "received":
                x.update(state="refused" if refuse else "kept", at=at, text=text)
