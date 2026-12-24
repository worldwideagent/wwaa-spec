"""The rules of WWAP Ledger as short, readable Python. The text in ledger.md decides.

Signatures are checked first under WWAP Core. Here a record counts as signed by the identity that it names."""

import datetime

import wwap_core as core
from wwap_core import SKEW, Refused, canonical, digest, instant, raw_digest

ZERO = "shake256-512:" + "0" * 128
LONGEST_GAP = datetime.timedelta(seconds=300)
PAUSES_A_DAY = datetime.timedelta(seconds=21600)
TURNS_A_QUARTER = 3  # LDG-016, point 6
DAY, LONGEST_TRANSFER, MISSING_FOR = datetime.timedelta(days=1), datetime.timedelta(days=31), datetime.timedelta(days=30)
CLOSED_FOR = datetime.timedelta(days=90, seconds=600)
START_OF_TIME = instant("1970-01-01T00:00:00Z")
ALWAYS_CRITICAL = core.EXTENSIONS + ("book/1",)
VERSION = 1  # of ledger.md


def _bytes(name):
    return bytes.fromhex(name.split(":")[1])


def _seconds(value):
    return datetime.timedelta(seconds=value)


def name_of(parts):
    """N(x) of section 2: the raw-bytes digest of C(x)."""
    return raw_digest(canonical(parts))


# The form of one record
def _sorted(items, key=lambda x: x):
    keys = [key(x) for x in items]
    if keys != sorted(set(keys)):
        raise Refused("MALFORMED", "order")


def _fit(*pairs):
    """Members of one record that have to fit each other."""
    if any(a != b for a, b in pairs):
        raise Refused("BINDING_MISMATCH", "members do not fit each other")


def check_form(record, expected):
    """What one record shows alone. The two types without signatures have their own path."""
    kind = (record.get("type"), record.get("version"))
    if kind in (("wwap.entry", 1), ("wwap.certificate", 1)) or kind == ("wwap.book-read", 1) and "signatures" not in record:
        if kind[0] != expected:
            raise Refused("BINDING_MISMATCH", "another record type")
        if not core.fits(record, expected):
            raise Refused("MALFORMED", "schema")
    else:
        core.check_record(record, expected, ALWAYS_CRITICAL)
    if expected == "wwap.book":
        if record["ledger_version"] != VERSION:
            raise Refused("UNSUPPORTED_RECORD", "the book follows another version of ledger.md")
        first = record["term"] == "0"
        _sorted(record["members"])
        if not record["quorum"] <= len(record["members"]) < 2 * record["quorum"]:
            raise Refused("MALFORMED", "quorum")
        rules = record["rules"]
        for name in ("opens_with", "prices", "compare_above"):
            _sorted(rules[name], lambda x: x["asset_id"])
        _sorted(rules["limits"], lambda x: (x["book"], x["asset_id"], x["exponent"]))
        _sorted(rules["witnesses"])
        _sorted(rules["readers"])
        if len(record["writers"]) <= len(record["members"]) - record["quorum"] or set(rules["witnesses"]) & set(record["writers"]):
            raise Refused("MALFORMED", "too few writers, or a writer that is a witness")
        _fit((record["issuer"], record["writers"][0]), *((record[m] is None, first) for m in ("book", "previous", "enter_by")), (record["carried"] is None or first, True))
    if expected == "wwap.entry":
        for member, key in (("records", lambda x: x), ("names", lambda x: x["name"]), ("spent", lambda x: (x["identity"], x["key_id"], x["asset_id"], x["exponent"])),
                            ("limits", lambda x: (x["book"], x["asset_id"], x["exponent"])), ("postings", lambda x: (x["account"], x["part"], x["asset_id"]))):
            _sorted(record[member], key)
        for link in (record["from"], record["to"]):
            _sorted(link and link["open"] or (), int)
        if any("signatures" in result for result in record["results"]):
            raise Refused("MALFORMED", "a result has no signatures")
    if expected == "wwap.cosign":
        _fit((record["ready_from"] is None, record["statement"] != "ready"))
    if expected == "wwap.turn" and int(record["epoch"]) > (instant(record["issued_at"]) - START_OF_TIME).total_seconds():
        raise Refused("MALFORMED", "an epoch from the future")
    if expected in ("wwap.transfer", "wwap.paid-in") and record["amount"]["amount"] == "0":
        raise Refused("MALFORMED", "no amount")
    if expected == "wwap.transfer":
        path = [record["book"], *record["via"], record["to_book"]]
        if instant(record["expires_at"]) - instant(record["issued_at"]) > LONGEST_TRANSFER:
            raise Refused("MALFORMED", "period")
        _fit((len(set(path)), len(path)))
    if expected == "wwap.book-read":
        _sorted(record["names"])
        _fit((record["issuer"] is None, record["audience"] is None), (record["issuer"] is None, "signatures" not in record))
    return record


def tolerance(members, quorum, places=None):
    """LDG-002: how many members can be lost, and how many can be dishonest. places has the number of members behind each place."""
    if not (4 <= members <= 13 and quorum <= members < 2 * quorum):
        raise Refused("MALFORMED", "quorum")
    out, sizes = {"can_be_lost": members - quorum, "can_be_dishonest": 2 * quorum - members - 1}, sorted(places or [1] * members, reverse=True)
    _fit((sum(sizes), members))
    return {**out, **{"places_" + name[7:]: sum(sum(sizes[:i + 1]) <= number for i in range(len(sizes))) for name, number in out.items()}}


# LDG-006 The tree over the entries
def extend(edge, name):
    """Add one digest to a tree. edge has the last tile of each level, from the bottom, and nothing else is needed to go on."""
    item, level, fresh = _bytes(name), 0, True
    while level < len(edge):
        if not fresh:
            edge[level][-1] = item
        elif len(edge[level]) < 16:
            edge[level].append(item)
            fresh = False
        else:
            if level + 1 == len(edge):
                edge.append([_bytes(raw_digest(b"".join(edge[level])))])
            edge[level] = [item]
        item = _bytes(raw_digest(b"".join(edge[level])))
        level += 1


def edge_root(edge):
    return raw_digest(b"".join(edge[-1]))


def tiles_of(names):
    """Every tile, by level."""
    levels, row = [], [_bytes(n) for n in names]
    while not levels or len(levels[-1]) > 1:
        levels.append([b"".join(row[i:i + 16]) for i in range(0, max(1, len(row)), 16)])
        row = [_bytes(raw_digest(t)) for t in levels[-1]]
    return levels


def root(names):
    return raw_digest(tiles_of(names)[-1][0])


def path(names, position):
    """The tiles that lead from one entry to the root."""
    return [level[position // 16 ** (n + 1)] for n, level in enumerate(tiles_of(names))]


def check_path(size, top, position, tiles):
    """Return the digest of the entry at this position, when the tiles lead from it to the root of a history of this size."""
    if not 0 <= position < size:
        raise Refused("BINDING_MISMATCH", "position")
    row, place, below, found = size, position, None, None
    for tile in tiles:
        number, place = divmod(place, 16)
        if row <= 1 and below is not None or len(tile) != 64 * min(16, row - 16 * number):
            raise Refused("BINDING_MISMATCH", "length of a tile or of the path")
        item = tile[64 * place:64 * place + 64]
        if below is not None and item != below:
            raise Refused("BINDING_MISMATCH", "a tile is not named above")
        found, below = found or item, _bytes(raw_digest(tile))
        row, place = (row + 15) // 16, number
    if row != 1 or below != _bytes(top):
        raise Refused("BINDING_MISMATCH", "root")
    return "shake256-512:" + found.hex()


def beginning(size, top, tiles, shorter):
    """The root that this history had when it had shorter entries. tiles is the path of entry shorter - 1."""
    if shorter == 0:
        return raw_digest(b"")
    if shorter > size:
        raise Refused("BINDING_MISMATCH", "not a longer history")
    check_path(size, top, shorter - 1, tiles)
    last, new = shorter - 1, None
    for tile in tiles:
        last, place = divmod(last, 16)
        kept = tile[:64 * (place + 1)] if new is None else tile[:64 * place] + new
        new = _bytes(raw_digest(kept))
        if last == 0:
            break
    return "shake256-512:" + new.hex()


# LDG-007 The state
KEYS = {"balance": ("account", "part", "asset_id", "exponent"), "name": ("name",), "spent": ("identity", "key_id", "asset_id", "exponent"),
        "book": ("book",), "transit": ("book", "sequence"), "limit": ("book", "asset_id", "exponent")}
MORE = {"balance": ("delta",), "name": ("position", "until"), "spent": ("delta", "until"), "book": ("sent", "returned", "refused", "open"), "transit": ("account", "asset_id", "exponent", "amount"), "limit": ("amount",)}


def row_key(row):
    return name_of({m: row[m] for m in ("row",) + KEYS[row["row"]]})


def _pairs(rows):
    return sorted((_bytes(row_key(r)), _bytes(name_of(r))) for r in rows)


def _node(pairs, depth=0):
    """The bytes of the node for all rows whose keys share their first hexadecimal digits."""
    if len(pairs) <= 16:
        return b"\x00" + b"".join(key + value for key, value in pairs)
    parts = [[] for _ in range(16)]
    for pair in pairs:
        parts[int(pair[0].hex()[depth], 16)].append(pair)
    return b"\x01" + b"".join(_bytes(raw_digest(_node(part, depth + 1))) if part else bytes(64) for part in parts)


def state(rows):
    pairs = _pairs(rows)
    return {"count": str(len(pairs)), "root": raw_digest(_node(pairs)) if pairs else ZERO}


def state_path(rows, key):
    """The nodes that show the row with this key, or that there is none."""
    pairs, nodes, digits = _pairs(rows), [], key.split(":")[1]
    while pairs:
        nodes.append(_node(pairs, len(nodes)))
        pairs = [p for p in pairs if p[0].hex().startswith(digits[:len(nodes)])] if len(pairs) > 16 else []
    return nodes


def check_state_path(stated, key, nodes):
    """Return the digest of C(row) for this key, or None when the nodes prove that the state has no such row."""
    above, digits = _bytes(stated["root"]), key.split(":")[1]
    for depth in range(129):
        if above == bytes(64):
            _fit((len(nodes), depth))
            return None
        if depth >= len(nodes) or _bytes(raw_digest(nodes[depth])) != above:
            raise Refused("BINDING_MISMATCH", "a node is missing or is not named above")
        node = nodes[depth]
        if node[:1] == b"\x00":
            _fit((len(nodes), depth + 1))
            rows = {node[i:i + 64]: node[i + 64:i + 128] for i in range(1, len(node), 128)}
            return "shake256-512:" + rows[_bytes(key)].hex() if _bytes(key) in rows else None
        place = 1 + 64 * int(digits[depth], 16)
        above = node[place:place + 64]


# LDG-003 to LDG-005, LDG-022, LDG-027 to LDG-030, LDG-041, LDG-048 to LDG-050 and LDG-052: one entry after the other
USES = {  # what an entry of this kind can contain besides since and the name of a pause, and what it cannot be without
    "post": ("records names spent by postings results", ""), "carry": ("records names postings", "postings"), "turn": ("records", "records"), "members": ("records", "records"),
    "limit": ("records limits", "limits"), "out": ("records names spent by to postings", "records names by to postings"), "in": ("records from postings", "records from postings"),
    "refused": ("records from", "records from"), "pass": ("records from to postings", "records from to postings"), "taken": ("to postings", "to postings"), "back": ("to postings", "to postings")}


class Book:
    """The state of a book, computed from its entries alone. Every entry is taken whole or not at all."""

    def __init__(self, name, carried=None):
        self.name, self.carried = name, carried
        self.rows, self.size, self.edge, self.last, self.ended = {}, 0, [[]], "", False
        self.recent = []  # recorded_at, who and the number of opened accounts of each entry that LDG-052 counts
        self.used, self.whole = set(), True  # every name in the entries that this book holds, and whether it holds all entries
        self.carrying = carried is not None and carried["state"] != state(self._without_positions(()))

    @property
    def root(self):
        return edge_root(self.edge)

    def state(self):
        return state(self.rows.values())

    def get(self, *key):
        return self.rows.get(key, {})

    def enter(self, entry):
        _fit((entry["book"], self.name), (entry["position"], str(self.size)))
        if self.ended:
            raise Refused("EPOCH_ENDED", "the term has ended")
        at = entry["recorded_at"]
        if at < self.last:
            raise Refused("BINDING_MISMATCH", "recorded before the entry that it follows")
        if entry["kind"] not in USES:
            raise Refused("UNSUPPORTED_CRITICAL", "kind")
        rows = {key: row for key, row in self.rows.items() if row.get("until") is None or row["until"] > at}
        self._kind(entry)
        self._other_books(entry, rows)
        self._postings(entry, rows)
        self._names(entry, rows)
        self._spent(entry, rows)
        for item in entry["limits"]:
            _fit((item["book"] == self.name, False))
            self._put(rows, "limit", item)
        self.recent.append((at, self.who(entry), len(self.opens(entry)) if not _frees(entry) else None))
        self.used |= {n["name"] for n in entry["names"]}
        self.rows, self.size, self.last, self.ended = rows, self.size + 1, at, entry["kind"] == "members"
        self.carrying = self.carrying and state(self._without_positions(rows.values())) != self.carried["state"]
        extend(self.edge, digest(entry))

    def _have(self):
        return {row["account"] for row in self.rows.values() if row["row"] == "balance"}

    def opens(self, entry):
        """LDG-052: the identities that get money and have no balance yet."""
        have = self._have()
        return {p["account"] for p in entry["postings"] if _is_identity(p["account"]) and p["account"] not in have and int(p["delta"]) > 0}

    def who(self, entry):
        """LDG-052: for whom this entry counts. All identities without a balance count as one."""
        return entry["by"] and (entry["by"] if entry["by"] in self._have() else "without a balance")

    @staticmethod
    def _without_positions(rows):
        """LDG-048: what the older ledger can know. A change of writer adds a pause and moves the positions."""
        return [{**row, "position": "0"} if row["row"] == "name" else row for row in rows if row.get("name") != "pause"]

    @staticmethod
    def _put(rows, kind, row):
        rows[(kind, *(row[m] for m in KEYS[kind]))] = {"row": kind, **row}

    def _kind(self, entry):
        can, must = (set(words.split()) for words in USES[entry["kind"]])
        names = [n for n in entry["names"] if n["name"] != "pause"]
        used = {m for m in ("records", "spent", "by", "from", "to", "limits", "postings", "results") if entry[m]} | ({"names"} if names else set())
        if not must <= used <= can or entry["kind"] in ("turn", "members") and len(entry["records"]) != 1:
            raise Refused("BINDING_MISMATCH", "a member that does not belong to this kind")
        _fit(([n["until"] for n in entry["names"] if n["name"] == "pause"], [None] * (entry["since"] is not None)))
        if entry["kind"] != "turn" and (entry["kind"] == "carry") != self.carrying:
            raise Refused("BINDING_MISMATCH", "an older ledger is carried over first, and once")

    def _postings(self, entry, rows):
        sums = {}
        for p in entry["postings"]:
            key, change = ("balance", *(p[m] for m in KEYS["balance"])), int(p["delta"])
            sums[p["asset_id"], p["exponent"]] = sums.get((p["asset_id"], p["exponent"]), 0) + change
            new, other = int(rows.get(key, {"delta": "0"})["delta"]) + change, p["account"].startswith("book:")
            if other and p["part"] == "held" and entry["kind"] not in ("out", "pass", "taken", "back"):
                raise Refused("BINDING_MISMATCH", "money in transit moves only under section 10")
            if p["account"].startswith("old:") and change > 0 and entry["kind"] != "carry":
                raise Refused("BINDING_MISMATCH", "an account of an older ledger gets nothing new")
            if change < 0 and entry["kind"] == "post":
                if not entry["records"] or _is_identity(p["account"]) and p["part"] == "free" and not entry["by"]:
                    raise Refused("NOT_AUTHORIZED", "nothing says who allowed this")
                if (p["account"], p["part"]) == ("own", "free") and (entry["by"] or {n["name"][:8] for n in entry["names"] if n["name"] != "pause"} != {"outside:"}):
                    raise Refused("NOT_AUTHORIZED", "money comes only from outside")
            floor = 0
            if other and p["part"] == "free":
                floor = -int(rows.get(("limit", p["account"][5:], p["asset_id"], p["exponent"]), {"amount": "0"})["amount"])
            if change < 0 and new < floor and (p["account"], p["part"]) != ("own", "free"):
                raise Refused("FUNDS_NOT_AVAILABLE")
            if len(str(abs(new))) > 38:
                raise Refused("BINDING_MISMATCH", "the result does not fit its encoding")
            rows.pop(key, None)
            if new:
                self._put(rows, "balance", {**{m: p[m] for m in KEYS["balance"]}, "delta": str(new)})
        if any(sums.values()):
            raise Refused("BINDING_MISMATCH", "the changes do not add up to zero")

    def _names(self, entry, rows):
        lowers = entry["kind"] in ("post", "out") and any(p["part"] == "free" and int(p["delta"]) < 0 for p in entry["postings"])
        if lowers and all(n["last"] is not None or n["name"] == "pause" for n in entry["names"]):
            raise Refused("BINDING_MISMATCH", "what lowers a free part counts once, under its name")
        for item in entry["names"]:
            row = rows.get(("name", item["name"]))
            if item["last"] is None and (row or item["name"] in self.used):
                raise Refused("NOT_CURRENT", "used before")
            if item["last"] is not None and (not row or row["position"] != item["last"]):
                raise Refused("BINDING_MISMATCH", "not the last entry with this name")
            if item["until"] is not None and item["until"] < entry["recorded_at"]:
                raise Refused("BINDING_MISMATCH", "until lies before the entry")
            self._put(rows, "name", {"name": item["name"], "position": entry["position"], "until": item["until"]})

    def _spent(self, entry, rows):
        for item in entry["spent"]:
            row = rows.get(("spent", *(item[m] for m in KEYS["spent"])), {"delta": "0", "until": ""})
            total = int(row["delta"]) + int(item["delta"])
            if total < 0 or item["until"] <= entry["recorded_at"] or item["until"] < row["until"]:
                raise Refused("BINDING_MISMATCH", "total of a working key")
            self._put(rows, "spent", {**item, "delta": str(total)})

    # Payments between two books. book:N free is what this book owes N, or below zero what N owes it. book:N held is on its way to N
    def _other_books(self, entry, rows):
        kind, came, goes = entry["kind"], entry["from"], entry["to"]
        for link in (came, goes):
            _fit((link is not None and link["book"] == self.name, False))
        count = lambda other: rows.get(("book", other), {"book": other, "sent": "0", "returned": "0", "refused": "0", "open": ["0"]})
        more = lambda row, *members, **k: self._put(rows, "book", {**row, **{m: str(int(row[m]) + 1) for m in members}, **k})
        moves = lambda *pairs: _fit((sorted((p["account"], p["part"], p["asset_id"], p["exponent"], int(p["delta"])) for p in entry["postings"]), sorted(pairs)))
        unit = sorted({(p["asset_id"], p["exponent"], abs(int(p["delta"]))) for p in entry["postings"]})
        if came:
            row = count(came["book"])
            if not any(key[:2] == ("limit", came["book"]) for key in rows):
                raise Refused("NOT_AUTHORIZED", "no limit names this book")
            _fit((came["open"], still_open(row["open"], came["sequence"])), (came["refused"], str(int(row["refused"]) + (kind == "refused"))), (kind == "pass" and came["book"] == goes["book"], False))
            more(row, *(["refused"] if kind == "refused" else []), open=came["open"])
            if kind == "in":
                _fit((len(unit), 1))
                to = [p["account"] for p in entry["postings"] if not p["account"].startswith("book:")]
                _fit((len(to), 1), (any(a.startswith(("own", "old:")) for a in to), False))
                moves(("book:" + came["book"], "free", *unit[0][:2], -unit[0][2]), (to[0], "free", *unit[0]))
        if kind in ("out", "pass"):
            row, own = count(goes["book"]), [p for p in entry["postings"] if p["account"] == "own"]
            amounts, price = [p for p in entry["postings"] if p["account"] == "book:" + goes["book"]], sum(int(p["delta"]) for p in own)
            _fit((goes["sequence"], row["sent"]), (goes["entry"], None), (goes["open"], None), (goes["account"] is None, False), (len(amounts), 1), (price >= 0, True), (kind == "out" or not own, True), (kind == "out" and goes["account"] != entry["by"], False))
            source, money, amount = goes["account"] if kind == "out" else "book:" + came["book"], (amounts[0]["asset_id"], amounts[0]["exponent"]), int(amounts[0]["delta"])
            moves((source, "free", *money, -amount - price), ("book:" + goes["book"], "held", *money, amount), *([("own", "free", *money, price)] if own else []))
            more(row, "sent")
            self._put(rows, "transit", {"book": goes["book"], "sequence": goes["sequence"], "account": goes["account"], "asset_id": money[0], "exponent": money[1], "amount": str(amount)})
        if kind == "back":
            found = rows.pop(("transit", goes["book"], goes["sequence"]), None)
            _fit((found is None, False), (goes["entry"] is None, False), (goes["open"], None), (goes["account"], found and found["account"]))
            money = (found["asset_id"], found["exponent"])
            moves(("book:" + goes["book"], "held", *money, -int(found["amount"])), (found["account"], "free", *money, int(found["amount"])))
            more(count(goes["book"]), "returned")
        if kind == "taken":
            _fit((goes["open"] is None, False))
            done = [k for k in rows if k[:2] == ("transit", goes["book"]) and int(k[2]) < int(goes["open"][-1]) and k[2] not in goes["open"]]
            sums = {}
            for found in map(rows.pop, done):
                sums[found["asset_id"], found["exponent"]] = sums.get((found["asset_id"], found["exponent"]), 0) + int(found["amount"])
            _fit((goes["entry"] is None, False), (goes["account"], None), (bool(sums), True))
            moves(*(("book:" + goes["book"], part, *money, sign * total) for money, total in sums.items() for part, sign in (("held", -1), ("free", 1))))


def _is_identity(account):
    return account != "own" and not account.startswith(("book:", "old:"))


def _frees(entry):
    """LDG-052: money that was set aside reaches its owner without limits and prices."""
    return any(_is_identity(p["account"]) and p["part"] == "held" and int(p["delta"]) < 0 for p in entry["postings"])


def still_open(numbers, decided):
    """LDG-029: the open numbers after the decision about one of them. The last one stands for all that follow."""
    number, last = int(decided), int(numbers[-1])
    if number < last and decided not in numbers or number - last > 256:
        raise Refused("BINDING_MISMATCH", "this number is not open")
    left = [n for n in numbers[:-1] if n != decided] + ([numbers[-1]] if number < last else [str(n) for n in range(last, number)] + [str(number + 1)])
    if len(left) > 257:
        raise Refused("BINDING_MISMATCH", "too many numbers are open")
    return left


def _listed(items, unit):
    """The amount in this asset, or zero."""
    return next((int(x["amount"]) for x in items if (x["asset_id"], x["exponent"]) == (unit["asset_id"], unit["exponent"])), 0)


def check_rules(book, entry, rules):
    """LDG-052: what the rules of a book say about its next entry."""
    if _frees(entry):
        return
    at, opened, changes = instant(entry["recorded_at"]), book.opens(entry), [(p, int(p["delta"])) for p in entry["postings"]]
    if entry["by"]:
        others = [count for when, who, count in book.recent if who == book.who(entry) and count is not None and at - instant(when) < DAY]
        if len(others) + 1 > rules["entries_per_day"] or sum(others) + len(opened) > rules["accounts_per_day"]:
            raise Refused("BUSY", "enough for one day")
    listed = lambda name, p: _listed(rules[name], p)
    if any(int(x["amount"]) > _listed([y for y in rules["limits"] if y["book"] == x["book"]], x) for x in entry["limits"]):
        raise Refused("NOT_AUTHORIZED", "a higher limit than the rules allow")
    if entry["kind"] in ("post", "in") and any(p["account"] in opened and change < listed("opens_with", p) for p, change in changes):
        raise Refused("BINDING_MISMATCH", "too little to open an account")
    if entry["kind"] in ("post", "out") and not any(_is_identity(p["account"]) and p["part"] == "held" for p, _ in changes):
        for p in (p for p, change in changes if _is_identity(p["account"]) and change < 0):
            if sum(c for q, c in changes if (q["account"], q["asset_id"], q["exponent"]) == ("own", p["asset_id"], p["exponent"])) != listed("prices", p):
                raise Refused("BINDING_MISMATCH", "not the price")


def check_order(order, book, writers):
    """LDG-031: whether a record that orders money has effect in this book. Returns the most that its signer pays for the entry."""
    named = order.get("extensions", {}).get("book/1")
    _fit((order.get("record_keeper", order["issuer"]) in writers, True), (named and named["book"], book), ("book/1" in order.get("critical_extensions", ()), True))
    return named["fee"]


def next_book(transfer, book):
    """LDG-050: the book that follows this one on the way of the money, or None at its end."""
    way = [transfer["book"], *transfer["via"], transfer["to_book"], None]
    if book not in way:
        raise Refused("BINDING_MISMATCH", "this book is not on the way")
    return way[way.index(book) + 1]


def begins(record):
    """LDG-041: the name under which a record counts once, and the instant after which it cannot take effect any more. None when the record begins no matter."""
    kind = record["type"]
    if kind in ("wwap.payment", "wwap.transfer"):
        return name_of([kind, record["issuer"], record[kind[5:] + "_id"]]), record["expires_at"]
    if kind == "wwap.acceptance":
        return name_of([kind, record["audience"], record["caller"], record["operation_key"]]), None
    return {"wwap.paid-in": (record.get("name"), None), "wwap.entry": (digest(record), None)}.get(kind)


def _may_refuse(book, came, transfer, follows, papers, rules):
    """LDG-029: whether the limit, the rules or the next book leave no other way than to refuse this payment."""
    money = transfer["amount"]
    unit, amount = (money["asset_id"], money["exponent"]), int(money["amount"])
    has = lambda account, part: int(book.get("balance", account, part, *unit).get("delta", "0"))
    if has("book:" + came["book"], "free") - amount < -int(book.get("limit", came["book"], *unit).get("amount", "0")):
        return True
    if follows is None:
        return transfer["to_account"] in book.opens({"postings": [{"account": transfer["to_account"], "delta": "1"}]}) and amount < _listed(rules["opens_with"], money)
    known = [e for e in papers.values() if e["type"] == "wwap.entry" and e["kind"] == "limit" and e["book"] == follows and any(x["book"] == book.name for x in e["limits"])]
    given = [_listed([x for x in e["limits"] if x["book"] == book.name], money) for e in sorted(known, key=lambda e: int(e["position"]))]
    return not given or has("book:" + follows, "free") + has("book:" + follows, "held") + amount > given[-1]


def check_papers(book, entry, papers, rules, doubt=False, unproven=()):
    """What an entry rests on. papers maps digests to signed records, to entries of other books whose certificate was checked, and to entries of this book.
    doubt says that this member itself has a reason under LDG-024, LDG-046 or the document of the rules to refuse a payment of another book.
    unproven has the digests of records whose signature does not verify. A later book does not look at the signature of a transfer (LDG-027)."""
    kind, came, goes = entry["kind"], entry["from"], entry["to"]

    def paper(name, is_entry=True):
        if name not in papers:
            raise Refused("EVIDENCE_MISSING")
        _fit((is_entry and papers[name]["type"] != "wwap.entry", False))
        return papers[name]

    if kind in ("post", "out") and set(unproven) & set(entry["records"]):
        raise Refused("SIGNATURE_INVALID")
    moved = lambda e, account: sum(int(p["delta"]) for p in e["postings"] if p["account"] == account)
    if entry["by"] and entry["by"] not in {paper(name, False).get(m) for name in entry["records"] for m in ("issuer", "caller", "owner")}:
        raise Refused("NOT_AUTHORIZED", "by did not sign any of these records")
    if kind == "post":
        if not book.whole and not entry["postings"] and any(n["last"] is None and n["until"] for n in entry["names"]):
            raise Refused("EVIDENCE_MISSING", "an earlier entry could have a name that has ended")
        _check_post(book, entry, paper, rules)
        if not entry["by"] and any(paper(name, False)["type"] in ("wwap.payment", "wwap.transfer", "wwap.close", "wwap.identity", "wwap.revocation") for name in entry["records"]):
            raise Refused("BINDING_MISMATCH", "by does not name who caused this entry")
    if kind in ("post", "out"):
        _check_names(entry, [paper(name, False) for name in entry["records"]], rules)
    if kind in ("out", "in", "refused", "pass"):
        named = [paper(name, False) for name in entry["records"]]
        transfer = next((r for r in named if r["type"] == "wwap.transfer"), None)
        if transfer is None:
            raise Refused("BINDING_MISMATCH", "records does not name the order of the owner")
        me, follows, money = book.name, next_book(transfer, book.name), transfer["amount"]
    if kind in ("out", "pass"):
        opened = [r for r in named if r["type"] == "wwap.entry" and r["kind"] == "limit" and r["book"] == follows and any((x["book"], x["asset_id"], x["exponent"]) == (me, money["asset_id"], money["exponent"]) for x in r["limits"])]
        _fit((goes["book"], follows), (goes["account"], transfer["issuer"]))
        if not opened:
            raise Refused("BINDING_MISMATCH", "records names no limit of the next book for this one")
    if kind == "out":
        _fit((transfer["book"], me), (moved(entry, "book:" + follows), int(money["amount"])), ({(p["asset_id"], p["exponent"]) for p in entry["postings"]}, {(money["asset_id"], money["exponent"])}),
             ([(n["name"], n["until"]) for n in entry["names"] if n["name"] != "pause"], [(name_of([transfer["type"], transfer["issuer"], transfer["transfer_id"]]), transfer["expires_at"])]))
        if entry["recorded_at"] >= transfer["expires_at"]:
            raise Refused("NOT_CURRENT", "the transfer has expired")
    if kind in ("in", "refused", "pass"):
        sent = paper(came["entry"])
        _fit((sent["kind"] in ("out", "pass"), True), (sent["book"], came["book"]), (sent["to"] and (sent["to"]["book"], sent["to"]["sequence"]), (me, came["sequence"])),
             (digest(transfer) in sent["records"], True), (moved(sent, "book:" + me), int(money["amount"])))
        if int(came["sequence"]) > int(book.get("book", came["book"]).get("open", ["0"])[-1]) and instant(entry["recorded_at"]) - instant(sent["recorded_at"]) <= MISSING_FOR:
            raise Refused("BINDING_MISMATCH", "an earlier payment is missing")
        if kind == "refused" and not doubt and not _may_refuse(book, came, transfer, follows, papers, rules):
            raise Refused("NOT_AUTHORIZED", "nothing forbids this payment")
        if kind != "refused":
            _fit((entry["recorded_at"] >= sent["recorded_at"], True), (kind == "in", follows is None), (moved(entry, "book:" + came["book"]), -int(money["amount"])), ({(p["asset_id"], p["exponent"]) for p in entry["postings"]}, {(money["asset_id"], money["exponent"])}))
        if kind == "in":
            _fit((moved(entry, transfer["to_account"]), int(money["amount"])))
    if kind in ("back", "taken"):
        theirs, returned = paper(goes["entry"]), int(book.get("book", goes["book"]).get("returned", "0"))
        _fit((theirs["book"], goes["book"]), (theirs["from"] and (theirs["from"]["book"], theirs["from"]["sequence"]), (book.name, goes["sequence"])))
        if kind == "back":
            if theirs["kind"] != "refused":
                raise Refused("NOT_AUTHORIZED", "only a refusal returns the money")
            mine = paper(theirs["from"]["entry"])
            _fit((mine["book"], book.name), (mine["to"] and (mine["to"]["book"], mine["to"]["sequence"]), (goes["book"], goes["sequence"])))
        if int(theirs["from"]["refused"]) != returned + (kind == "back"):
            raise Refused("BINDING_MISMATCH", "another refusal comes first")
        _fit((goes["open"], theirs["from"]["open"] if kind == "taken" else None))


def _check_names(entry, named, rules):
    """LDG-041: what lets an entry lower a free part begins its matter there. LDG-052: the owner allows the price."""
    names, lowers = {n["name"]: n for n in entry["names"]}, any(p["part"] == "free" and int(p["delta"]) < 0 for p in entry["postings"])
    for record in named:
        begun, order = begins(record), record["type"] in ("wwap.payment", "wwap.transfer")
        if begun and (order or lowers) and not (record["type"] == "wwap.entry" and entry["kind"] == "out"):
            _fit((begun[0] in names and names[begun[0]]["last"] is None, True))
            _fit((record["type"] == "wwap.acceptance" or names[begun[0]]["until"] == (begun[1] and max(begun[1], entry["recorded_at"])), True))
        if order and lowers:
            allowed = record if record["type"] == "wwap.transfer" else record.get("extensions", {}).get("book/1")
            _fit((allowed and allowed["book"], entry["book"]))
            if _listed(rules["prices"], record["amount"]) > int(allowed["fee"]):
                raise Refused("LIMIT_TOO_LOW", "the price is higher than the owner allowed")


def _check_post(book, entry, paper, rules):
    """LDG-005 and LDG-028: money from outside, a debt that was paid, and LDG-041: a close without an acceptance."""
    changes = {(p["account"], p["part"], p["asset_id"], p["exponent"]): int(p["delta"]) for p in entry["postings"]}
    if any(account == "own" and part == "free" and change < 0 for (account, part, *_), change in changes.items()):
        found, wanted = {}, {}
        for record in (paper(name, False) for name in entry["records"]):
            if record["type"] != "wwap.paid-in" or record["book"] != book.name or record["issuer"] not in rules["witnesses"]:
                raise Refused("NOT_AUTHORIZED", "no witness of this book saw the money")
            found.setdefault(record["name"], []).append(record)
        for same in found.values():
            if len({r["issuer"] for r in same}) < rules["witnesses_needed"] or any((r["account"], r["amount"]) != (same[0]["account"], same[0]["amount"]) for r in same):
                raise Refused("NOT_AUTHORIZED", "too few witnesses say the same")
            for account, sign in (("own", -1), (same[0]["account"], 1)):
                key = (account, "free", same[0]["amount"]["asset_id"], same[0]["amount"]["exponent"])
                wanted[key] = wanted.get(key, 0) + sign * int(same[0]["amount"]["amount"])
        if wanted != changes or sorted(found) != [n["name"] for n in entry["names"] if n["name"] != "pause"]:
            raise Refused("NOT_AUTHORIZED", "the witnesses saw something else")
    for (account, *place), change in changes.items():
        if account.startswith("book:") and change < 0 and entry["records"]:
            _fit((len(entry["records"]), 1), ([n["name"] for n in entry["names"] if n["name"] != "pause"], entry["records"]), (changes, {(account, *place): change, ("own", *place): -change}))
            theirs = paper(entry["records"][0])
            _fit((theirs["book"], account[5:]), (theirs["kind"], "post"), ([(p["part"], p["asset_id"], p["exponent"], int(p["delta"])) for p in theirs["postings"] if p["account"] == "book:" + book.name], [(*place, -change)]))
    for record in [paper(name, False) for name in entry["records"]]:
        if record["type"] == "wwap.transfer":
            _fit((record["book"], book.name), (entry["postings"], []), (entry["recorded_at"] >= record["expires_at"], True))
        if record["type"] == "wwap.close":
            name = name_of(["wwap.acceptance", record["audience"], record["caller"], record["operation_key"]])
            ends = [instant(n["until"]) if n["until"] else None for n in entry["names"] if n["name"] == name and n["last"] is None]
            _fit((ends or [instant(entry["recorded_at"]) + CLOSED_FOR], [instant(entry["recorded_at"]) + CLOSED_FOR]))


def counted(records, not_accepted=()):
    """Leave out a record whose digest a reader cannot accept now (WIR-021). The same list for every check, including a later term."""
    blocked = set(not_accepted or ())
    return [record for record in records if not blocked or digest(record) not in blocked]


# LDG-012, LDG-014 and LDG-020 to LDG-024: what others can rely on
def _agreed(record, cosigns, term, statement, history, not_accepted=()):
    """At least a quorum of the members of this term made this statement about this record. Statements in not_accepted are left out."""
    who = set()
    for item in cosigns:
        _fit((item["statement"], statement), (item["subject"], digest(record)), (item["size"], history["size"]), (item["root"], history["root"]), *((item[m], record[m]) for m in ("book", "term", "epoch")))
        if item["issuer"] not in term["members"]:
            raise Refused("NOT_AUTHORIZED", "not a member")
        if not not_accepted or digest(item) not in not_accepted:
            who.add(item["issuer"])
    if len(who) < term["quorum"]:
        raise Refused("NOT_AUTHORIZED", "no quorum")


def check_consents(record, consents):
    """LDG-001: everyone whom a book names agreed to this record, and the keeper of an older ledger too."""
    _fit(*((item["book_record"], digest(record)) for item in consents))
    if not {*record["writers"], *record["members"], *([record["carried"]["keeper"]] if record["carried"] else [])} <= {record["issuer"], *(item["issuer"] for item in consents)}:
        raise Refused("NOT_AUTHORIZED", "a consent is missing")


def carried_twice(first, second):
    """LDG-048: whether the keeper of an older ledger agreed to two books that take it over. Each is a book record with consents."""
    given = [(x["record"]["carried"]["keeper"], x["record"]["carried"]["last"]) for x in (first, second) if x["record"]["carried"]
             and x["record"]["carried"]["keeper"] in {x["record"]["issuer"], *(c["issuer"] for c in x["consents"] if c["book_record"] == digest(x["record"]))}]
    return len(given) == 2 and given[0] == given[1] and digest(first["record"]) != digest(second["record"])


def check_head(head, term, book, not_accepted=(), not_checked=()):
    """LDG-012: a covered checkpoint of this term. Statements `checkpoint` in not_accepted and all statements in not_checked are left out (LDG-014, WIR-021)."""
    checkpoint, turn = head["checkpoint"], head["turn"]
    _fit((checkpoint["book"], book), (checkpoint["term"], term["term"]), (checkpoint["epoch"] == "0", turn is None))
    writer = term["writers"][0]
    if turn:
        record, writer = turn["record"], turn["record"]["writer"]
        _fit(*((record[m], checkpoint[m]) for m in ("book", "term", "epoch")), (int(record["start"]["size"]) <= int(checkpoint["size"]), True))
        if writer not in term["writers"]:
            raise Refused("NOT_AUTHORIZED", "not a possible writer")
        _agreed(record, turn["cosigns"], term, "turn", record["start"], not_checked)
    if checkpoint["writer"] != writer:
        raise Refused("NOT_AUTHORIZED", "not the writer of this epoch")
    _agreed(checkpoint, head["cosigns"], term, "checkpoint", checkpoint, {*not_accepted, *not_checked})
    return checkpoint


def check_entry_path(checkpoint, entry, tiles):
    _fit((entry["book"], checkpoint["book"]), (check_path(int(checkpoint["size"]), checkpoint["root"], int(entry["position"]), [core.unb64(t) for t in tiles]), digest(entry)))


def check_certificate(certificate, accepted, known=None, not_accepted=(), not_checked=()):
    """LDG-014. accepted is the name of the book that the reader trusts, and known is the newest book record that it has confirmed. Returns what is proven.
    not_accepted lists digests of statements the reader cannot accept now, and not_checked those whose signature it cannot check at all, for example in a suite that it does not know."""
    book, term, begin = certificate["book"], known, 0
    for part in certificate["terms"]:
        record = check_form(part["record"], "wwap.book")
        check_consents(record, part["consents"])
        if part["proof"] is None:
            if record is not certificate["terms"][0]["record"] or digest(record) != accepted:
                raise Refused("NOT_AUTHORIZED", "not the first record of this book")
            _fit((accepted, book))
        else:
            if term is None:
                raise Refused("EVIDENCE_MISSING", "the term before is not known")
            head, entry = check_head(part["proof"]["head"], term, book, not_accepted, not_checked), part["proof"]["entry"]
            _fit((record["book"], book), (record["previous"], digest(term)), (record["term"], str(int(term["term"]) + 1)), (entry["kind"], "members"), (entry["records"], [digest(record)]),
                 (int(entry["position"]), int(head["size"]) - 1))
            check_entry_path(head, entry, part["proof"]["tiles"])
            if entry["recorded_at"] >= record["enter_by"]:
                raise Refused("NOT_CURRENT", "entered too late")
            begin = int(head["size"])
        term = record
    if term is None:
        raise Refused("EVIDENCE_MISSING", "no book record")
    head = check_head(certificate["head"], term, book, not_accepted, not_checked)
    _fit((begin <= int(head["size"]), True))
    for item in certificate["entries"]:
        check_entry_path(head, item["entry"], item["tiles"])
    return {"term_record": digest(term), "size": head["size"], "root": head["root"], "entries": [item["entry"]["position"] for item in certificate["entries"]]}


# LDG-014 and LDG-021 as repaired: which signatures of a certificate need keys that count now
class Keys:
    """What one reader holds to check signatures: its clock, records of identities, delegations, revocations, and the digests that it recorded in time itself."""

    def __init__(self, at, identities=(), delegations=(), revocations=(), recorded=()):
        self.at, self.identities, self.delegations, self.revocations, self.recorded = at, list(identities), list(delegations), list(revocations), set(recorded)

    def _of(self, record, items, member="identity"):
        name = record[core.SIGNER.get(record["type"], "issuer")]
        return sorted((x for x in items if (x[member] or digest(x)) == name), key=lambda x: int(x.get("sequence", x.get("identity_sequence", "0"))))

    def now(self, record):
        """WIR-021 for a statement that this reader sees for the first time, or one that it recorded in time."""
        if digest(record) in self.recorded:
            return self.earlier(record)
        mine = self._of(record, self.identities)
        if not mine:
            raise Refused("BINDING_MISMATCH", "no identity record of the signer")
        core.check_signer(record, core.identity_state(mine), self.at, self._of(record, self.delegations), self._of(record, self.revocations))

    def earlier(self, record):
        """An accepted source recorded it in time: a good signature under one earlier key state is enough."""
        mine, first = self._of(record, self.identities), None
        by_name = {digest(x): x for x in mine}
        for last in reversed(mine):  # each record with those before it, also in a branch of a fork
            chain = [last]
            while chain[0]["previous"] in by_name:
                chain.insert(0, by_name[chain[0]["previous"]])
            try:
                state = core.identity_state(chain)
            except Refused as error:
                first = first or error
                continue
            for item in [None] + [d for d in self._of(record, self.delegations) if d["identity_sequence"] == state["sequence"]]:
                try:
                    return core.check_signer(record, state, item["not_before"] if item else self.at, [item] if item else ())
                except Refused as error:
                    first = first or error
        raise first or Refused("BINDING_MISMATCH", "no identity record of the signer")

    def counts(self, record):
        try:
            self.now(record)
            return True
        except Refused:
            return False


def signed_in(certificate):
    """Every signed record of a certificate, and beside it whether it is a statement checkpoint of a head."""
    heads = [part["proof"]["head"] for part in certificate["terms"] if part["proof"]] + [certificate["head"]]
    for part in certificate["terms"]:
        yield from ((record, False) for record in (part["record"], *part["consents"]))
    for head in heads:
        yield from ((record, False) for record in (head["checkpoint"], *((head["turn"]["record"], *head["turn"]["cosigns"]) if head["turn"] else ())))
        yield from ((record, True) for record in head["cosigns"])


def check_signed_certificate(certificate, accepted, known, keys, not_accepted=()):
    """The reader goes forward. In each head a quorum of statements checkpoint counts with present keys, others are left out. This quorum is a source under WIR-021 for all that its members had to check first.
    not_accepted is the same list as everywhere else: digests the reader cannot accept now."""
    check_form(certificate, "wwap.certificate")
    left, unknown = set(not_accepted), set()
    for record, counted_now in signed_in(certificate):
        if counted_now:
            if not keys.counts(record):
                left.add(digest(record))
        elif record["type"] == "wwap.cosign":  # a statement turn: those that the reader can check are enough when they are a quorum
            try:
                keys.earlier(record)
            except Refused:
                unknown.add(digest(record))
        else:
            keys.earlier(record)
    return check_certificate(certificate, accepted, known, left, unknown)


def later_start(told, record):
    """LDG-026: a later wwap.book record from which a reader starts. told is its digest from the source of the name, or from the user."""
    _fit((digest(check_form(record, "wwap.book")), told))
    return record


def keep_statement(record, covered):
    """LDG-021: whether an old member gives its statement for this checkpoint with its identity keys. covered says that it holds the proof that the checkpoint ended the term. Epoch and instant do not matter."""
    return covered and record["statement"] == "checkpoint"



def check_change(old, new, entry, history, consents, ready, not_accepted=()):
    """LDG-020: what a present member checks before it confirms the end of its term. history is the one before the entry."""
    check_form(new, "wwap.book")
    _fit((new["book"], entry["book"]), (new["previous"], digest(old)), (new["term"], str(int(old["term"]) + 1)), (entry["records"], [digest(new)]))
    if entry["recorded_at"] >= new["enter_by"]:
        raise Refused("NOT_CURRENT", "entered too late")
    consents, ready = counted(consents, not_accepted), counted(ready, not_accepted)
    check_consents(new, consents)
    if len(set(old["members"]) & {new["issuer"], *(c["issuer"] for c in consents)}) < old["quorum"]:
        raise Refused("NOT_AUTHORIZED", "too few of the present members agree")
    first = {"book": entry["book"], "term": new["term"], "epoch": "0"}
    for item in ready:
        _fit((item["statement"], "ready"), (item["subject"], digest(new)), (item["size"], history["size"]), (item["root"], history["root"]), *((item[m], first[m]) for m in first))
    if not set(new["members"]) <= {item["issuer"] for item in ready}:
        raise Refused("EVIDENCE_MISSING", "a new member is not ready")
    if len({item["issuer"] for item in ready if item["issuer"] in new["members"] and item["ready_from"] == {"held": "0", "checked": "0"}}) < new["quorum"]:
        raise Refused("NOT_AUTHORIZED", "too few of the new members have checked every entry")


def older_entry(head, present, tiles, term=None, not_accepted=()):
    """LDG-023: what a service does with an entry that an older term or epoch certified. present is a covered checkpoint of the present one, or None."""
    if term is not None:
        head = check_head(head, term, head["checkpoint"]["book"], not_accepted)
    if present is None or int(present["size"]) < int(head["size"]):
        return "wait"
    if beginning(int(present["size"]), present["root"], tiles, int(head["size"])) != head["root"]:
        raise Refused("BOOK_CONFLICT")
    return "act"


def is_conflict(first, second, tiles, term=None, not_accepted=()):
    """LDG-024: whether two proven statements of one book contradict each other. For two checkpoints, tiles is the path of the last entry of the shorter history in the longer one."""
    if term is not None:
        try:
            for item in (first, second):
                _agreed(item["record"], item["cosigns"], term, "turn", item["record"]["start"], not_accepted)
        except Refused:
            return False
        first, second = first["record"], second["record"]
    if first["type"] == "wwap.entry":
        return first["position"] == second["position"] and digest(first) != digest(second)
    if first["type"] == "wwap.turn":
        return (first["term"], first["epoch"]) == (second["term"], second["epoch"]) and digest(first) != digest(second)
    short, long = sorted((first, second), key=lambda c: int(c["size"]))
    return beginning(int(long["size"]), long["root"], tiles, int(short["size"])) != short["root"]


def stops(first, second, tiles, term, book_term=None, not_accepted=()):
    """LDG-024: whether the reader refuses new statements of the book because of these two. term is the newest one that it had confirmed before."""
    if not is_conflict(first, second, tiles, book_term, not_accepted):
        return False
    records = (first["record"], second["record"]) if book_term is not None else (first, second)
    return all(int(x["term"]) >= int(term) for x in records if "term" in x)


def compare_heads(relied, shown, waits=False):
    """LDG-046: what follows from the heads that holders show. relied is the covered checkpoint on which this book relied, tiles the path of the last entry of the shorter history in the longer one, and waits says that a large credit depends on it."""
    for item in shown:
        if is_conflict(relied, item["checkpoint"], [core.unb64(t) for t in item["tiles"]]):
            raise Refused("BOOK_CONFLICT")
    if waits and len(shown) < 2:
        return "wait"
    return "go on" if any(int(item["checkpoint"]["size"]) >= int(relied["size"]) for item in shown) else "tell the user"


def to_list(records, terms, faults=(), proofs=(), extended=True):
    """LDG-047: which of these records a public list of one book keeps, as positions. terms has the known book records by term, and faults the positions of records that prove a fault.
    proofs has a list of positions for each covered checkpoint: the checkpoint, and the statements and the turn that prove it. extended says whether the newest of them extends the others."""
    newest = {}
    order = lambda record, number: (int(record["term"]), int(record["epoch"]), int(record.get("start", record)["size"]), record["issued_at"], number)
    for number, record in enumerate(records):
        statement, term = record["type"] == "wwap.cosign", terms.get(record["term"])
        signer = record["issuer" if statement else "writer"]
        if term and signer in term["members" if statement else "writers"]:
            kind = (record["type"], record.get("statement"), signer)
            newest[kind] = max(newest.get(kind, order(record, number)), order(record, number))
    covered = max(proofs, key=lambda parts: order(records[parts[0]], parts[0])) if proofs and extended else [n for parts in proofs for n in parts]
    return sorted({place[-1] for place in newest.values()} | set(covered) | set(faults))


# LDG-009 to LDG-011, LDG-016, LDG-017, LDG-019, LDG-021 and LDG-040: one member
def check_since(entry, covered, pulse_seconds):
    """LDG-019. covered lists the instants that c can be: for the newest covered checkpoint, and for the one before it (or None before the first one). It is empty in a book that has none yet."""
    at, allowed = instant(entry["recorded_at"]), set() if covered else {None}
    for c in covered:
        gap = at - instant(c) if c else None
        allowed.add(c if gap is not None and gap > LONGEST_GAP and (gap > _seconds(pulse_seconds) or entry["kind"] == "turn") else None)
    _fit((entry["since"] in allowed, True))


def check_reach(record, covered, pulse_seconds):
    """LDG-019: whether at most pulse_seconds + 300 seconds have passed from c, as it is after the last entry, to issued_at. covered lists the instants that c can be."""
    latest = max((c for c in covered if c), default=None)
    if latest and instant(record["issued_at"]) - instant(latest) > _seconds(pulse_seconds) + LONGEST_GAP:
        raise Refused("NOT_CURRENT", "a pause that no entry states")


def grace(term, quoted=None):
    """LDG-019: how long after its instant a date passes. By then, an honest writer has followed all those that can fail, and the longest silence that no entry states is over."""
    own = 2 * (len(term["members"]) - term["quorum"]) * (_seconds(term["silent_seconds"]) + LONGEST_GAP) + _seconds(term["pulse_seconds"]) + LONGEST_GAP
    return max(own, grace(quoted)) if quoted else own


def new_date(date, entries, term, quoted=None):
    """LDG-019 and WIR-057: a date that others had to meet, after the pauses that these entries state."""
    added = None
    for entry in entries:
        if entry["since"] is not None and instant(date) + grace(term, quoted) > instant(entry["since"]):
            end, more = instant(entry["recorded_at"]), datetime.timedelta(0)
            if added is None or end - added >= DAY:
                added, more = end, core.AFTER_A_PAUSE
            date = (instant(date) + (end - instant(entry["since"])) + more).strftime("%Y-%m-%dT%H:%M:%SZ")
    return date


class Behind(Refused):
    """REPAIR of LDG-016: no error on the wire, but a reply to Submit that shows what this member has."""

    def __init__(self, shown):
        super().__init__("NOT_CURRENT", "the start leaves out what this member has")
        self.shown = shown


def proven_start(shown, term, book):
    """REPAIR of LDG-016, the side of the new writer: the epoch and the history that one reply proves, or None. Nothing less than a quorum counts."""
    epoch, start, turn, confirmed, covered = 0, None, shown.get("turn"), shown.get("confirmed"), shown.get("covered")
    try:
        if turn:
            record = turn["record"]
            _fit((record["book"], book), (record["term"], term["term"]))
            if record["writer"] not in term["writers"]:
                raise Refused("NOT_AUTHORIZED", "not a possible writer")
            _agreed(record, turn["cosigns"], term, "turn", record["start"])
            epoch, start = int(record["epoch"]), record["start"]
        if confirmed:
            checkpoint = confirmed["checkpoint"]
            _fit((checkpoint["book"], book), (checkpoint["term"], term["term"]))
            if turn:
                _fit((int(checkpoint["epoch"]), epoch), (checkpoint["writer"], turn["record"]["writer"]))
            elif checkpoint["writer"] not in (term["writers"][:1] if checkpoint["epoch"] == "0" else term["writers"]):
                raise Refused("NOT_AUTHORIZED", "not a possible writer")
            _agreed(checkpoint, confirmed["cosigns"], term, "seen", checkpoint)
            epoch, start = int(checkpoint["epoch"]), {m: checkpoint[m] for m in ("size", "root")}
        if start is None and covered:
            checkpoint = covered["checkpoint"]
            _fit((checkpoint["book"], book), (checkpoint["term"], term["term"]))
            if checkpoint["writer"] not in (term["writers"][:1] if checkpoint["epoch"] == "0" else term["writers"]):
                raise Refused("NOT_AUTHORIZED", "not a possible writer")
            _agreed(checkpoint, covered["cosigns"], term, "checkpoint", checkpoint)
            epoch, start = int(checkpoint["epoch"]), {m: checkpoint[m] for m in ("size", "root")}
    except (Refused, KeyError, TypeError):
        return None
    return start and (epoch, int(start["size"]), start)


def newest_covered(replies, term, book):
    """REPAIR of LDG-016: the newest covered checkpoint instant proven across replies, or None."""
    found = []
    for shown in replies:
        covered = shown.get("covered")
        if covered and proven_start({"covered": covered}, term, book):
            found.append(covered["checkpoint"]["issued_at"])
    return max(found, default=None)


def _complete_reply(shown, start, entries, papers, base):
    """Whether pooled entries and papers supply everything needed after the covered checkpoint for start."""
    if "entries" not in shown:
        return True
    covered = shown.get("covered")
    from_size = int(covered["checkpoint"]["size"]) if covered else 0
    size = int(start["size"])
    by_pos = {int(e["position"]): e for e in (*base, *entries, *(shown.get("entries") or ()))}
    if any(p not in by_pos for p in range(from_size, size)):
        return False
    need = [by_pos[p] for p in range(from_size, size)]
    turn_digest = digest(shown["turn"]["record"]) if shown.get("turn") else None
    for item in need:
        if any(name not in papers and name != turn_digest for name in item["records"]):
            return False
        if item["kind"] == "members" and not (papers.get("consents") and papers.get("ready")):
            return False
    if all(p in by_pos for p in range(size)) and root([digest(by_pos[p]) for p in range(size)]) != start["root"]:
        return False
    return True


def next_start(replies, tried, term, book, not_accepted=(), base=()):
    """REPAIR of LDG-016: from several replies and what the writer has tried, return the next start to try or None.
    Statements in not_accepted still count here (LDG-016: also with keys that have ended since)."""
    del not_accepted
    all_entries, all_papers = [], {}
    for shown in replies:
        all_entries.extend(shown.get("entries") or ())
        papers = shown.get("papers") or {}
        certificates = {**all_papers.get("certificates", {}), **papers.get("certificates", {})}
        all_papers.update(papers, **({"certificates": certificates} if certificates else {}))
    covered_by_size, candidates = [], []
    for shown in replies:
        for part in ({"turn": shown.get("turn")}, {"confirmed": shown.get("confirmed")}, {"covered": shown.get("covered")}):
            proven = proven_start(part, term, book)
            if proven and _complete_reply(shown, proven[2], all_entries, all_papers, base):
                candidates.append(proven)
                if "covered" in part and part["covered"]:
                    cp = part["covered"]["checkpoint"]
                    covered_by_size.append((int(cp["size"]), cp["issued_at"]))
    candidates.sort(key=lambda x: (-x[0], -x[1]))
    if any("start" in item for item in tried):
        tried_pairs = {(t["start"]["size"], t["start"]["root"], t.get("last_covered")) for t in tried}
        for _, size, start in candidates:
            best = max([c for s, c in covered_by_size if s <= size] + [t["last_covered"] for t in tried if t.get("last_covered") and int(t["start"]["size"]) <= size], default=None)
            if (start["size"], start["root"], best) not in tried_pairs:
                return start
        return None
    tried_starts = {(t["size"], t["root"]) for t in tried}
    for _, _, start in candidates:
        if (start["size"], start["root"]) not in tried_starts:
            return start
    return None


class Member:
    """What one member of a term signs. It holds the book from its first entry. Each step returns the statement that it makes."""

    def __init__(self, identity, record, line=(), covered=None, carried=None, forked=(), made=(), not_accepted=()):
        self.me, self.term, self.book, self.writer = identity, record, record["book"] or digest(record), record["writers"][0]
        self.epoch = self.promised = 0
        self.line = list(line)  # every entry that it holds
        self.begin = self.confirmed = self.seen = len(line)  # where the term begins, and how many entries it confirmed and has seen in this epoch
        self.turn, self.said, self.starts, self.carried = None, set(), {}, carried or record["carried"]  # said has each statement that it made, with the digest of its subject
        self.ended = {covered} if covered and line and line[-1]["kind"] == "members" else set()  # LDG-019: issued_at of the covered checkpoints that ended the term before
        self.covered, self.before = covered, None  # issued_at of the newest covered checkpoint that it knows, and of the one before it
        self.final = {"size": str(len(line)), "root": root([digest(e) for e in line])}  # the history that is final for it
        self.came, self.papers = {}, {}  # the entries for each root and the signed records that arrived, also with a message that this member refused
        self.proof, self.valid, self.head = None, None, None  # REPAIR: the checkpoint that it confirmed last with a quorum of seen, the valid turn that it follows, and the newest covered checkpoint, each with its statements
        self.forked = set(forked)  # the identities of which only this member holds a fork (WIR-020)
        self.made, self.kept, self.not_accepted = {}, {digest(r): r for r in made}, set(not_accepted)
        self.keys, self.signed = 0, {}  # how often it changed its keys, and with which of them it signed each statement last
        self.given = {}  # LDG-016, point 6: for each new writer when this member gave it a turn, and with which start and last_covered
        self.since, self.base = record["issued_at"], record["writers"][0]  # when and after whom the times of LDG-016 began. A planned turn does not change them

    def _line(self, history, entries):
        """The entries of this history: those that the member holds, continued by those that were sent, now or with an earlier copy."""
        line, size = self.starts.get(history["root"], self.line), int(history["size"])
        entries = self.came[history["root"]] = entries or self.came.get(history["root"], [])
        if entries:
            begin = int(entries[0]["position"])
            if begin > len(line):
                raise Refused("EVIDENCE_MISSING", "earlier entries")
            line = line[:begin] + entries
        if len(line) < size:
            raise Refused("EVIDENCE_MISSING", "entries")
        if root([digest(e) for e in line[:size]]) != history["root"]:
            raise Refused("BINDING_MISMATCH" if entries else "EVIDENCE_MISSING", "the entries do not give this root")
        return line[:size]

    def _same(self, line, size):
        return [digest(e) for e in line[:size]] == [digest(e) for e in self.line[:size]]

    def _over(self, history):
        """LDG-021: the term has ended with a longer history, or this member lacks the entries that show it."""
        end = int(self.final["size"])
        return int(history["size"]) < end and end > self.begin and (end > len(self.line) or self.line[end - 1]["kind"] == "members")

    def _say(self, statement, record):
        """LDG-036: a statement leaves with a signature of the present keys, also when the member made it before."""
        self.said.add((statement, digest(record)))
        self.signed[statement, digest(record)] = self.keys
        return statement

    def times(self, paused=""):
        """LDG-019: what c can be, after a pause that ended at this instant."""
        return [max(self.line[self.begin - 1]["recorded_at"] if c in self.ended else c, paused) for c in (self.covered, self.before) if c is not None]

    def _replay(self, line, known, papers, checkpoint=None, not_accepted=()):
        """LDG-010, points 3 to 5. Entries behind the known ones are new. Those that are final keep their instants."""
        issued_at = checkpoint and checkpoint["issued_at"]
        book, start, paused = Book(self.book, self.carried), self.turn and int(self.turn["start"]["size"]), ""
        papers = self._keep_papers(papers)
        for number, entry in enumerate(line):
            if number >= known:
                if book.ended:
                    raise Refused("EPOCH_ENDED", "the term has ended")
                check_form(entry, "wwap.entry")
                other = (entry["from"] or entry["to"] or {}).get("entry")
                if other and other in papers.get("certificates", ()):
                    cert = check_form(papers["certificates"][other], "wwap.certificate")
                    check_certificate(cert, cert["book"], not_accepted={*self.not_accepted, *not_accepted} if issued_at and number >= int(self.final["size"]) else ())
                    found = {digest(item["entry"]): item["entry"] for item in cert["entries"]}
                    _fit((other in found, True))
                    papers = {**papers, **found}
                check_papers(book, entry, papers, self.term["rules"])
                check_rules(book, entry, self.term["rules"])
                if entry["kind"] == "members":
                    new = papers.get(entry["records"][0]) if entry["records"] else None
                    if new is None:
                        raise Refused("EVIDENCE_MISSING", "the next book record")
                    check_change(self.term, new, entry, {"size": str(book.size), "root": book.root}, papers.get("consents", ()), papers.get("ready", ()), not_accepted)
                if (number == start or entry["kind"] == "turn") and issued_at:
                    _fit((entry["kind"], "turn"), (number, start), (entry["records"], [digest(self.turn)]))
                if issued_at and number >= int(self.final["size"]):
                    check_since(entry, self.times(paused), self.term["pulse_seconds"])
                    if not (self.covered or "") <= entry["recorded_at"] <= issued_at:
                        raise Refused("NOT_CURRENT", "recorded outside the time of this checkpoint")
                    if any(self.forked & {papers[name].get("issuer"), papers[name].get("caller")} for name in entry["records"] if name in papers):
                        raise Refused("IDENTITY_FORKED", "this member holds a fork of the signer")
            paused = entry["recorded_at"] if entry["since"] else paused
            book.enter(entry)
            book.ended = book.ended and number >= self.begin
        if checkpoint and self.turn and start == len(line) and not book.ended:
            raise Refused("BINDING_MISMATCH", "LDG-017: the first entry of this epoch names its turn")
        if checkpoint and not book.ended:
            check_reach(checkpoint, self.times(paused), self.term["pulse_seconds"])
        return book

    def _keep_papers(self, papers):
        """What came with entries stays, also the certificates of other books that came before."""
        certificates = {**self.papers.get("certificates", {}), **papers.get("certificates", {})}
        self.papers.update(papers, **({"certificates": certificates} if certificates else {}))
        return self.papers

    def _of_this_term(self, record):
        _fit((record["book"], self.book))
        if record["term"] != self.term["term"]:
            raise Refused(*("EPOCH_ENDED",) if int(record["term"]) < int(self.term["term"]) else ("EVIDENCE_MISSING", "a book record"))

    def _of_present_epoch(self, record):
        self._of_this_term(record)
        if int(record["epoch"]) < max(self.epoch, self.promised):
            raise Refused("EPOCH_ENDED")
        if int(record["epoch"]) > self.epoch:
            raise Refused("EVIDENCE_MISSING", "a turn")
        if record["writer"] != self.writer:
            raise Refused("NOT_AUTHORIZED", "not the writer of this epoch")

    def checkpoint(self, record, at, entries=(), papers=None):
        """LDG-010: a checkpoint arrives. What the member said once, it says again."""
        if ("seen", digest(record)) in self.said and not self._over(record):
            return self._say("seen", record)
        self._of_present_epoch(record)
        size, kept = int(record["size"]), max(self.confirmed, self.seen)
        if size <= kept and root([digest(e) for e in self.line[:size]]) != record["root"]:
            raise Refused("BOOK_CONFLICT")
        if size < max(kept, int(self.final["size"])):
            raise Refused("NOT_CURRENT", "shorter than what this member has seen or knows to be covered")
        line = self._line(record, list(entries))
        if not self._same(line, kept) or root([digest(e) for e in line[:int(self.final["size"])]]) != self.final["root"]:
            raise Refused("BOOK_CONFLICT")
        book = self._replay(line, kept, papers or {}, record)
        if abs(instant(record["issued_at"]) - instant(at)) > SKEW:
            raise Refused("NOT_CURRENT", "clock")
        _fit((book.state(), record["state"]))
        self.line, self.seen = line, size
        return self._say("seen", record)

    def show(self, record, cosigns, not_accepted=(), at=None):
        """LDG-040: the writer shows which members have seen the checkpoint. at is the clock of the member, and issued_at of its statement. Without it both are the instant of the checkpoint."""
        if ("checkpoint", digest(record)) in self.said and not self._over(record):
            return self._say("checkpoint", record)
        self._of_present_epoch(record)
        if ("seen", digest(record)) not in self.said:
            raise Refused("EVIDENCE_MISSING", "this member has not checked it")
        if self._over(record):
            raise Refused("NOT_CURRENT", "LDG-021: the term has ended")
        kept = [c for c in counted(cosigns, not_accepted) if (c["statement"], c["subject"]) == ("seen", digest(record)) and c["issuer"] in self.term["members"]]
        who = {c["issuer"] for c in kept}
        if self.me not in who or len(who) < self.term["quorum"]:
            raise Refused("EVIDENCE_MISSING", "too few members have seen it")
        if int(record["size"]) >= self.confirmed:
            self.proof = {"checkpoint": record, "cosigns": kept}
        self.confirmed = max(self.confirmed, int(record["size"]))
        self.made[digest(record)] = (record, at or record["issued_at"])
        return self._say("checkpoint", record)

    def resign(self, statement):
        """LDG-021 and WIR-029: sign a statement checkpoint that this member made again, with its identity keys alone. The digest stays the same.
        This program keeps the checkpoints for which show() gave the statement, and when, and not the statement itself. Real software compares the whole digest."""
        check_form(statement, "wwap.cosign")
        kept, (head, made_at) = self.kept.get(digest(statement)), self.made.get(statement["subject"], (None, None))
        same = kept is not None or head is not None and statement["issued_at"] == made_at and all(statement[m] == head[m] for m in ("book", "term", "epoch", "size", "root"))
        if statement["statement"] != "checkpoint" or statement["issuer"] != self.me or not same:
            raise Refused("BINDING_MISMATCH", "this member never made this statement")
        return {"digest": digest(statement), "keys": "identity"}

    def cover(self, record, cosigns, old=None, not_accepted=()):
        """LDG-012: a checkpoint of this term arrives with the confirmations of a quorum, or another one that ended the term before. old is then the record of that term."""
        if old and self.ended and digest(old) == self.term["previous"]:
            _fit((record["term"], old["term"]), (int(record["size"]), self.begin), (record["root"], root([digest(e) for e in self.line[:self.begin]])))
            self.ended.add(record["issued_at"])
        else:
            self._of_this_term(record)
        _agreed(record, cosigns, old or self.term, "checkpoint", record, not_accepted)
        if record["issued_at"] > (self.covered or ""):
            self.covered, self.before, self.final = record["issued_at"], self.covered or "", {m: record[m] for m in ("size", "root")}
            self.head = {"checkpoint": record, "cosigns": counted(cosigns, not_accepted)}

    def _proven(self, history, proof, not_accepted=()):
        """LDG-016, point 2: whether these statements show that at least one honest member has checked this history."""
        who = {c["issuer"] for c in counted(proof, not_accepted) if c["statement"] in ("seen", "checkpoint", "turn") and all(c[m] == x for m, x in (("book", self.book), ("term", self.term["term"]), *history.items()))}
        return len(who & set(self.term["members"])) >= 2 * self.term["quorum"] - len(self.term["members"])

    def _proven_covered(self, instant_at, line, proof, papers, not_accepted=()):
        """LDG-016, point 3: a newer covered checkpoint whose history start extends, shown with checkpoint from at least 2q - n members."""
        by_subject = {}
        for c in counted(proof, not_accepted):
            if c["statement"] == "checkpoint" and c["book"] == self.book and c["term"] == self.term["term"] and c["issuer"] in self.term["members"]:
                by_subject.setdefault(c["subject"], []).append(c)
        need = 2 * self.term["quorum"] - len(self.term["members"])
        for subject, items in by_subject.items():
            cp = papers.get(subject)
            if not cp or cp.get("type") != "wwap.checkpoint" or cp["issued_at"] != instant_at:
                continue
            if cp["book"] != self.book or cp["term"] != self.term["term"] or cp["writer"] not in (self.term["writers"][:1] if cp["epoch"] == "0" else self.term["writers"]):
                continue
            if int(cp["size"]) > len(line) or root([digest(e) for e in line[:int(cp["size"])]]) != cp["root"]:
                continue
            who = {c["issuer"] for c in items if (c["epoch"], c["size"], c["root"]) == (cp["epoch"], cp["size"], cp["root"])}
            if len(who) >= need:
                return True
        return False

    def _silent_since(self, at, passed):
        """LDG-016: the first instant at which the reason silent was true, or None. passed is when this member passed on a record that the writer still leaves out."""
        found = [instant(max(self.covered or "", self.since)) + _seconds(self.term["pulse_seconds"] + self.term["silent_seconds"])]
        if passed:
            found.append(instant(passed) + _seconds(self.term["silent_seconds"]))
        own = [(instant(e["recorded_at"]), instant(e["recorded_at"]) - instant(e["since"])) for n, e in enumerate(self.line) if e["since"] and n >= self.begin and e["since"] > max(self.since, self.line[self.begin - 1]["recorded_at"] if self.begin else "")]
        own = [(end, length) for end, length in own if length > _seconds(self.term["pulse_seconds"])]
        recent = [(end, length) for end, length in own if instant(at) - end < DAY]
        found += [end for i, (end, _) in enumerate(recent) if sum((length for _, length in recent[:i + 1]), datetime.timedelta(0)) > PAUSES_A_DAY][:1]
        return min(found)

    def holds(self):
        """REPAIR of LDG-016: what the reply has in place of the statement turn. Every record in it proves itself."""
        from_size = int(self.head["checkpoint"]["size"]) if self.head else self.begin
        line = self.line[from_size:self.confirmed]
        papers = {name: self.papers[name] for e in line for name in e["records"] if name in self.papers}
        if any(e["kind"] == "members" for e in line):
            for key in ("consents", "ready"):
                if key in self.papers:
                    papers[key] = self.papers[key]
        sides = [(e["from"] or e["to"] or {}).get("entry") for e in line]
        papers.update({name: self.papers[name] for name in sides if name in self.papers})
        mine = [(self.papers[name]["from"] or {}).get("entry") for e, name in zip(line, sides) if e["kind"] == "back" and name in self.papers]  # LDG-029: the return names the entry with which this book had sent the money
        papers.update({name: self.papers[name] for name in mine if name in self.papers})
        others = {*sides, *(name for e in line for name in e["records"])} & set(self.papers.get("certificates", ()))
        if others:
            papers["certificates"] = {name: self.papers["certificates"][name] for name in sorted(others)}
        return {"covered": self.head, "turn": self.valid, "confirmed": self.proof, "entries": line, "papers": papers}

    def ask_turn(self, record, at, passed=None, contradiction=None, signed_by=(), entries=(), papers=None, proof=(), ended=None, not_accepted=()):
        """LDG-016: a possible writer asks. passed is when this member passed a record to the writer that it still leaves out, and contradiction when it learned that the writer contradicts itself. ended is when another member first refused this member, the present writer, with EPOCH_ENDED."""
        if ("turn", digest(record)) in self.said and not self._over(record["start"]):
            return self._say("turn", record)
        self._of_this_term(record)
        epoch, size = int(record["epoch"]), int(record["start"]["size"])
        if epoch <= max(self.epoch, self.promised):
            raise Refused("EPOCH_ENDED")
        if record["writer"] not in self.term["writers"]:
            raise Refused("NOT_AUTHORIZED", "not a possible writer")
        if abs(instant(at) - instant(record["issued_at"])) > SKEW:
            raise Refused("NOT_CURRENT", "an old turn")
        if epoch > int((instant(at) - START_OF_TIME).total_seconds()):
            raise Refused("NOT_CURRENT", "a number ahead of the clock of this member")
        if (record["last_covered"] or "") < (self.covered or "") or size < self.confirmed:
            raise Behind(self.holds())
        line = None if size == self.confirmed and root([digest(e) for e in self.line[:size]]) != record["start"]["root"] else self._line(record["start"], list(entries))
        if line is None or not self._same(line, self.confirmed):
            raise Behind(self.holds())
        if record["last_covered"] != self.covered and not self._proven_covered(record["last_covered"], line, proof, {**self.papers, **(papers or {})}, not_accepted):
            raise Refused("EVIDENCE_MISSING", "the covered checkpoint of this instant")
        if size > self.confirmed and record["start"] != self.final and not self._proven(record["start"], proof, not_accepted):
            raise Refused("EVIDENCE_MISSING", "nothing shows that an honest member has checked this start")
        self._replay(line, self.confirmed, papers or {}, not_accepted=not_accepted)
        writers = self.term["writers"]
        rank = (writers.index(record["writer"]) - writers.index(self.base) - 1) % len(writers)
        silent = self._silent_since(at, passed)
        if ended and self.me == self.writer and (record["writer"], record["reason"]) != (self.me, "planned"):
            silent = min(silent, instant(ended))
        reasons = {"silent": silent, "fault": contradiction and instant(contradiction)}
        since, known = reasons.get(record["reason"]), any(x and x <= instant(at) for x in reasons.values())
        if record["reason"] == "planned" and (known or not {record["writer"], self.writer} <= set(signed_by)) or record["reason"] != "planned" and (since is None or 4 * (instant(at) - since) < _seconds(rank * self.term["silent_seconds"])):
            raise Refused("NOT_AUTHORIZED", "the reason is not true as far as this member can tell")
        given = self.given.setdefault(record["writer"], [])
        if sum(instant(at) - instant(when) < _seconds(self.term["silent_seconds"]) / 4 and same == (record["start"], record["last_covered"]) for when, same in given) >= TURNS_A_QUARTER:
            raise Refused("BUSY", "this new writer asks too often")
        given.append((at, (record["start"], record["last_covered"])))
        self.promised, self.starts[record["start"]["root"]] = epoch, line
        return self._say("turn", record)

    def turned(self, record, cosigns, entries=(), not_accepted=(), papers=None):
        """LDG-016 and LDG-017: a turn arrives with a quorum. Its start takes the place of what this member confirmed."""
        self._of_this_term(record)
        _agreed(record, cosigns, self.term, "turn", record["start"], not_accepted)
        if int(record["epoch"]) < self.epoch:
            raise Refused("EPOCH_ENDED")
        if int(record["epoch"]) == self.epoch:
            if digest(record) != digest(self.turn):
                raise Refused("BOOK_CONFLICT", "two turns for one epoch")
            return
        self.line, self.given = self._line(record["start"], list(entries)), {}
        self._keep_papers(papers or {})
        self.proof, self.valid = None, {"record": record, "cosigns": counted(cosigns, not_accepted)}
        self.turn, self.epoch, self.writer = record, int(record["epoch"]), record["writer"]
        self.promised, self.confirmed = max(self.promised, self.epoch), int(record["start"]["size"])
        self.seen, self.covered, self.final = self.confirmed, record["last_covered"], record["start"]
        self.before = None
        if record["reason"] != "planned":
            self.since, self.base = record["issued_at"], self.writer


def replace_note(accepted, place, wanted, answer="known", reached=True):
    """LDG-011: one replace, or the read after a lost answer. The signature may leave only when this says so. accepted is the last note written or accepted, or null before the first. answer is "lost" or "known". reached is false when the place cannot be reached."""
    if not reached:
        return {"leaves": False, "place": place}
    same, owns = place == wanted, place == accepted or (accepted is None and place is None)
    if answer == "lost":
        if same:
            return {"leaves": True, "place": place}
        if owns:
            return {"leaves": True, "place": wanted}
        return {"leaves": False, "place": place}
    if same:
        return {"leaves": True, "place": place}
    if owns:
        return {"leaves": True, "place": wanted}
    return {"leaves": False, "place": place}


def _older_note(a, b):
    """LDG-011: whether note a is older than note b: something in it is lower or shorter and nothing is higher or longer. The epochs count only in the same term, and the histories only with the same epoch."""
    if a["term"] != b["term"]:
        return int(a["term"]) < int(b["term"])
    pairs = [(int(a[m]), int(b[m])) for m in ("epoch", "promised")]
    if a["epoch"] == b["epoch"]:
        pairs += [(int(a[h]["size"]), int(b[h]["size"])) for h in ("confirmed", "seen")]
    return any(x < y for x, y in pairs) and not any(x > y for x, y in pairs)


def after_start(stored, note, held=(), covered=None, accepted=None):
    """LDG-011: what a member may sign after a start. held has the roots of the histories that it holds with all entries, and covered is a covered checkpoint with all its entries.
    accepted is the note that it wrote or accepted last. A case that does not name it means the note at the place, unless this one is newer than the note in storage."""
    everything = ["checkpoint", "seen", "turn"]
    if note is None:
        return []
    if accepted is not None and _older_note(note, accepted):
        return []  # the place lost notes, so this one counts as none
    if note == stored or note == accepted or accepted is None and _older_note(note, stored):
        return everything  # nothing was forgotten
    number = lambda x, *names: [int(x[n]) for n in names]
    if covered and (number(covered, "term", "epoch") > number(note, "term", "promised") or number(covered, "term", "epoch") == number(note, "term", "promised") and int(covered["size"]) >= int(note["seen"]["size"])):
        return everything
    if note["confirmed"]["root"] not in held:
        return []
    return everything if note["seen"]["root"] in held else ["turn"]


def start_from_state(name, checkpoint, rows, last_entry, tiles, carried=None, recent=()):
    """LDG-042: a book without the entries before a covered checkpoint. recent has the entries before it that the reader holds, in order, and at least those of the last 86,400 seconds."""
    if carried and last_entry["kind"] in ("carry", "turn"):
        raise Refused("EVIDENCE_MISSING", "an older ledger could still be on its way")
    if any(r.get("row") not in KEYS or set(r) != {"row", *KEYS[r["row"]], *MORE[r["row"]]} for r in rows):
        raise Refused("MALFORMED", "row")
    _fit((state(rows), checkpoint["state"]), (checkpoint["book"], name))
    size, parts = int(checkpoint["size"]), [core.unb64(t) for t in tiles]
    _fit((check_path(size, checkpoint["root"], size - 1, parts), digest(last_entry)))
    book = Book(name)
    book.rows = {(r["row"], *(r[m] for m in KEYS[r["row"]])): r for r in rows}
    book.size, book.last, book.ended = size, last_entry["recorded_at"], last_entry["kind"] == "members"
    book.edge = [[t[i:i + 64] for i in range(0, len(t), 64)] for t in parts]
    for entry in reversed(recent):  # back to the balances before this entry, which show the accounts that it opened
        for p in entry["postings"]:
            key = ("balance", *(p[m] for m in KEYS["balance"]))
            row = book.rows.pop(key, {"row": "balance", **p, "delta": "0"})
            if row["delta"] != p["delta"]:
                book.rows[key] = {**row, "delta": str(int(row["delta"]) - int(p["delta"]))}
        book.recent.insert(0, (entry["recorded_at"], book.who(entry), len(book.opens(entry)) if not _frees(entry) else None))
    book.rows = {(r["row"], *(r[m] for m in KEYS[r["row"]])): r for r in rows}
    book.used = {r["name"] for r in rows if r["row"] == "name"} | {n["name"] for entry in (*recent, last_entry) for n in entry["names"]}
    book.whole = len(recent) == size
    return book


def rebuild(name, checkpoints, names, entries, carried=None):
    """LDG-026: what a reader reports. checkpoints are covered ones from several holders, names the digests in the lowest tiles of the newest one, and entries what was found."""
    newest = max(checkpoints, key=lambda c: (int(c["term"]), int(c["epoch"]), int(c["size"]), c["issued_at"]))
    _fit((len(names), int(newest["size"])), (root(names), newest["root"]))
    found, book = {digest(e): e for e in entries}, Book(name, carried)
    missing = [str(i) for i, n in enumerate(names) if n not in found]
    if not missing:
        for n in names:
            book.enter(found[n])
            book.ended = False
        _fit((book.state(), newest["state"]))
    return {"size": newest["size"], "issued_at": newest["issued_at"], "missing": missing, "conflicts": [i for i, c in enumerate(checkpoints) if root(names[:int(c["size"])]) != c["root"]]}


def may_delete(rows, entries, position, keep_seconds, covered):
    """LDG-043: whether a holder may delete the signed records that this entry names. covered is issued_at of the newest covered checkpoint."""
    entry, needed = entries[position], set()
    for row in rows:
        if row["row"] == "name" and row["until"] is None:
            at = row["position"]
            while at is not None:
                needed.add(at)
                at = next(n["last"] for n in entries[int(at)]["names"] if n["name"] == row["name"])
        if row["row"] == "transit":
            needed |= {e["position"] for e in entries if e["kind"] in ("out", "pass") and (e["to"]["book"], e["to"]["sequence"]) == (row["book"], row["sequence"])}
    return entry["kind"] not in ("members", "turn") and entry["position"] not in needed and instant(covered) - instant(entry["recorded_at"]) > _seconds(keep_seconds)


# LDG-031 to LDG-037: with the other documents
def check_book_quote(quote, record):
    """LDG-031: what a caller checks in a quote that is paid from a book. record is the present book record that it accepts."""
    core.check_record(quote, "wwap.quote", ALWAYS_CRITICAL)
    paid_from = quote.get("extensions", {}).get("book/1")
    if paid_from is None or "book/1" not in quote.get("critical_extensions", ()) or not core.fits(paid_from, "book/1"):
        raise Refused("MALFORMED", "book/1")
    _fit((paid_from, {"book": record["book"] or digest(record), "term_record": digest(record), "fee": "0"}), (quote["record_keeper"] in record["writers"], True))


def proven_result(quote, record, certificate, proven):
    """LDG-032: the entry that contains this receipt, hold, operation or payment result. proven is the return value of check_certificate."""
    _fit((certificate["book"], quote["extensions"]["book/1"]["book"]), (record["issuer"], quote["record_keeper"]))
    for item in certificate["entries"]:
        if item["entry"]["position"] in proven["entries"] and digest(record) in map(digest, item["entry"]["results"]):
            return item["entry"]["position"]
    raise Refused("BINDING_MISMATCH", "no covered entry contains this record")


def prove_reply(body, quote, accepted):
    """LDG-032: a reply whose records come from a book. Returns the position of the entry behind each record without signatures."""
    proofs = [r for r in body.get("with", body.get("records", [])) if r.get("type") == "wwap.certificate"]
    without = [r for r in [body.get("operation"), body.get("receipt"), *body.get("with", ()), *body.get("records", ())] if r and "signatures" not in r and r.get("type") != "wwap.certificate"]
    found = []
    for record in without:
        if not proofs:
            raise Refused("EVIDENCE_MISSING", "a record of the book without its proof")
        found.append(proven_result(quote, record, proofs[0], check_certificate(check_form(proofs[0], "wwap.certificate"), accepted)))
    return found


def book_limit(limits, writers, asset_id, exponent):
    """LDG-034: the limits of a working key at a book, from the limits of its delegation. writers has every identity that is or was a writer of the book."""
    fits = [x for x in limits if (x["asset_id"], x["exponent"]) == (asset_id, exponent)]
    named = [x for x in fits if x["record_keeper"] in writers] or [x for x in fits if x["record_keeper"] is None]
    if not named:
        raise Refused("NOT_AUTHORIZED", "no entry applies")
    return {name: str(min(int(x[name]) for x in named)) for name in ("max_per_operation", "max_total")}


def authority_counts(record_type, by_core, position=None, ended=None):
    """LDG-051: whether a signature still has authority after a revocation or a change of keys. by_core is the answer of WIR-021 and WIR-023 for this receiver. For a record that decides about an entry,
    position is that of this entry, and ended that of the entry that names the end of the authority, or None."""
    if record_type in ("wwap.book", "wwap.book-consent", "wwap.turn", "wwap.checkpoint", "wwap.cosign"):
        return by_core
    return ended is None or position < ended


def may_see(entry, asker, term, signers=(), books=(), admitted=(), next_term=None, consents=(), what="entry", not_accepted=()):
    """LDG-038: whether this identity gets an entry, a row or a node. signers signed the records of the entry, books are the books in which the asker is a writer or member, and admitted are those whom rules admits.
    next_term is a wwap.book record of the next term with consents from present members (identity keys)."""
    group = {*term["writers"], *term["members"]}
    if next_term is not None:
        book_name = term["book"] or digest(term)
        if (next_term.get("type") == "wwap.book" and next_term.get("book") == book_name and next_term.get("previous") == digest(term)
                and next_term.get("term") == str(int(term["term"]) + 1)):
            blocked = set(not_accepted or ())
            agreed = ({next_term["issuer"]} if digest(next_term) not in blocked else set()) | {c["issuer"] for c in counted(consents, not_accepted) if c.get("book_record") == digest(next_term)}
            if len(set(term["members"]) & agreed) >= term["quorum"]:
                group |= {*next_term["writers"], *next_term["members"]}
    readers = {*admitted, *term.get("rules", {}).get("readers", ())}
    if what in ("row", "node") or entry is None:
        return asker in group | readers
    inside = {p["account"] for p in entry["postings"]} | {link["account"] for link in (entry["to"],) if link}
    return (entry["kind"] in ("limit", "turn", "members") or asker in group | readers | {*signers, *inside}
            or any(link and link["book"] in books for link in (entry["from"], entry["to"])))


def newest_entries(entries, names):
    """LDG-037: the positions of the entries that a certificate shows for names of LDG-041: for each name the newest entry with it."""
    newest = {n["name"]: int(e["position"]) for e in entries for n in e["names"]}
    return sorted({newest[name] for name in names if name in newest})


def answers(asked, writer):
    """LDG-037: only the present writer answers a question of Core, such as a lookup."""
    if asked != writer:
        raise Refused("EPOCH_ENDED")


def check_read_reply(names, objects):
    """LDG-037: the names that a reply answers. A record is found by its digest and everything else by its raw-bytes digest."""
    found = []
    for item in objects:
        data = core.unb64(item)
        try:
            found.append(raw_digest(data) if raw_digest(data) in names else digest(core.parse(data)))
        except (Refused, KeyError, TypeError, AttributeError):
            raise Refused("BINDING_MISMATCH", "an object that nobody asked for")
    if not set(found) <= set(names) or len(set(found)) != len(found):
        raise Refused("BINDING_MISMATCH", "an object that nobody asked for")
    return sorted(found)
