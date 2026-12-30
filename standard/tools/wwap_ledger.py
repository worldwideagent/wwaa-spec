"""The rules of WWAP Ledger as short, readable Python. The text in ledger.md decides.

Signatures are checked first under WWAP Core. Here a record counts as signed by the identity that it names."""

import datetime
from copy import deepcopy

import wwap_core as core
from wwap_core import SKEW, Refused, canonical, digest, instant, raw_digest

ZERO = "shake256-512:" + "0" * 128
LONGEST_GAP = datetime.timedelta(seconds=300)
PAUSES_A_DAY = datetime.timedelta(seconds=21600)
TURNS_A_QUARTER = 3  # LDG-016, point 6
DAY, LONGEST_TRANSFER, MISSING_FOR = datetime.timedelta(days=1), datetime.timedelta(days=31), datetime.timedelta(days=30)
CLOSED_FOR = datetime.timedelta(days=90, seconds=600)
START_OF_TIME = instant("1970-01-01T00:00:00Z")
VERSION = 1  # of ledger.md
ALWAYS_CRITICAL = core.EXTENSIONS + ("book/1", "pay-out/1")
OF_THE_KEEPER = ("own", "reversible", "missing")
PLACES = ("own", "free"), ("reversible", "held"), ("reversible", "free")  # LDG-054: where a payment from outside stands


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


def _result_type(result):
    """WIR-003 also applies to a book's unsigned statements."""
    kind, version = result.get("type"), result.get("version")
    if not isinstance(kind, str) or not kind or type(version) is not int or not 1 <= version <= 65535:
        raise Refused("MALFORMED", "result type or version")
    rule = core.RECORDS.get((kind, version))
    if not rule or rule["signer"] is None:
        raise Refused("UNSUPPORTED_RECORD", "result type or version")
    return rule


def check_form(record, expected):
    """What one record shows alone. The two types without signatures have their own path."""
    kind = (record.get("type"), record.get("version"))
    if kind in (("wwap.entry", 1), ("wwap.certificate", 1)) or kind == ("wwap.book-read", 1) and "signatures" not in record:
        if kind[0] != expected:
            raise Refused("BINDING_MISMATCH", "another record type")
        if not core.fits(record, expected):
            raise Refused("MALFORMED", "schema")
    else:
        known = (*ALWAYS_CRITICAL, "outside/1") if expected == "wwap.checkpoint" else ALWAYS_CRITICAL
        core.check_record(record, expected, known)
    if expected == "wwap.book":
        if record["ledger_version"] != VERSION:
            raise Refused("UNSUPPORTED_RECORD", "the book follows another version of ledger.md")
        first = record["term"] == "0"
        _sorted(record["members"])
        if not record["quorum"] <= len(record["members"]) < 2 * record["quorum"]:
            raise Refused("MALFORMED", "quorum")
        rules = record["rules"]
        for name in ("opens_with", "prices", "compare_above", "reversible"):
            _sorted(rules[name], lambda x: x["asset_id"])
        _sorted(rules["limits"], lambda x: (x["book"], x["asset_id"], x["exponent"]))
        _sorted(rules["witnesses"], lambda x: (x["account"], x["identity"]))
        of_account = [x["account"] for x in rules["witnesses"]]
        if any(not rules["witnesses_needed"] <= of_account.count(x) < 2 * rules["witnesses_needed"] for x in of_account):
            raise Refused("MALFORMED", "too few or too many witnesses of an account outside")
        _sorted(rules["readers"])
        if len(record["writers"]) <= len(record["members"]) - record["quorum"] or {x["identity"] for x in rules["witnesses"]} & set(record["writers"]):
            raise Refused("MALFORMED", "too few writers, or a writer that is a witness")
        _check_standby(record)
        _fit((record["issuer"], record["writers"][0]), *((record[m] is None, first) for m in ("book", "previous")), (record["enter_by"] is None, first or record["rescue"] is not None),
             (record["carried"] is None or first, True), (record["rescue"] is None or not first, True))
    if expected == "wwap.entry":
        for member, key in (("records", lambda x: x), ("names", lambda x: x["name"]), ("spent", lambda x: (x["identity"], x["key_id"], x["asset_id"], x["exponent"])),
                            ("limits", lambda x: (x["book"], x["asset_id"], x["exponent"])), ("postings", lambda x: (x["account"], x["part"], x["asset_id"]))):
            _sorted(record[member], key)
        for link in (record["from"], record["to"]):
            _sorted(link and link["open"] or (), int)
        for result in record["results"]:
            _result_type(result)
            if "signatures" in result:
                raise Refused("MALFORMED", "a result has no signatures")
    if expected == "wwap.cosign":
        _fit((record["ready_from"] is None, record["statement"] != "ready"))
    if expected == "wwap.turn" and int(record["epoch"]) > (instant(record["issued_at"]) - START_OF_TIME).total_seconds():
        raise Refused("MALFORMED", "an epoch from the future")
    if expected == "wwap.transfer" and record["amount"]["amount"] == "0":
        raise Refused("MALFORMED", "no amount")
    if expected == "wwap.checkpoint" and "outside/1" in record.get("extensions", {}):
        shown = record["extensions"]["outside/1"]
        if "outside/1" in record.get("critical_extensions", ()) or not core.fits(shown, "outside/1"):
            raise Refused("MALFORMED", "outside/1")
        _sorted(shown, lambda x: (x["asset_id"], x["exponent"]))
    if expected == "wwap.transfer":
        path = [record["book"], *record["via"], record["to_book"]]
        if instant(record["expires_at"]) - instant(record["issued_at"]) > LONGEST_TRANSFER:
            raise Refused("MALFORMED", "period")
        _fit((len(set(path)), len(path)))
    if expected == "wwap.book-read":
        _sorted(record["names"])
        _fit((record["issuer"] is None, record["audience"] is None), (record["issuer"] is None, "signatures" not in record))
    return record


def _check_standby(record):
    """LDG-002 and LDG-059: what a book record says about standby members."""
    standby = record["standby"]
    if any((record[m] is None) != (standby is None) for m in ("standby_quorum", "replace_seconds", "rescue_seconds")):
        raise Refused("MALFORMED", "standby members and their numbers stand together")
    if standby is not None:
        _sorted(standby)
        if not record["standby_quorum"] <= len(standby) < 2 * record["standby_quorum"] or set(standby) & {*record["members"], *(x["identity"] for x in record["rules"]["witnesses"])}:
            raise Refused("MALFORMED", "quorum of the standby members, or a standby member that is a member or a witness")
        if record["quorum"] == len(record["members"]) or record["writers"][0] not in record["members"]:
            raise Refused("MALFORMED", "with standby members one member can be spared, and the first writer is a member")
        if _seconds(record["replace_seconds"]) <= grace(record) or _seconds(record["rescue_seconds"]) < 2 * grace(record):
            raise Refused("MALFORMED", "replace_seconds or rescue_seconds is too short for these members")
    if record["rescue"] is not None:
        _sorted(record["rescue"]["old_members"])


def tolerance(members, quorum, places=None, standby=None, standby_quorum=None):
    """LDG-002: how many members can be lost, and how many can be dishonest. places has the number of members behind each place."""
    if not (4 <= members <= 13 and quorum <= members < 2 * quorum):
        raise Refused("MALFORMED", "quorum")
    out, sizes = {"can_be_lost": members - quorum, "can_be_dishonest": 2 * quorum - members - 1}, sorted(places or [1] * members, reverse=True)
    _fit((sum(sizes), members))
    out = {**out, **{"places_" + name[7:]: sum(sum(sizes[:i + 1]) <= number for i in range(len(sizes))) for name, number in out.items()}}
    if standby is None:
        return out
    if quorum == members:
        raise Refused("MALFORMED", "with standby members one member can be spared")
    of_standby = tolerance(standby, standby_quorum)
    return {**out, "standby_can_be_lost": of_standby["can_be_lost"], "standby_can_be_dishonest": of_standby["can_be_dishonest"], "rescue_needs": members - quorum + 1}


def shown_after_rescue(members, quorum, old_members):
    """LDG-002: what software shows about a term that began by rescue. members and quorum are those of the halted term, and old_members is how many of them took part."""
    enough = old_members - (members - quorum)
    return {"old_members": old_members, "cheating_old_members_enough": enough, "warns": enough < 2 * quorum - members}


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
        if tiles:
            raise Refused("BINDING_MISMATCH", "an empty prefix has no path")
        return raw_digest(b"")
    if shorter == size and not tiles:
        return top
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
        self.matters = {}  # LDG-054 and LDG-058: the entries with each name
        self.debts = {}  # LDG-057: for each other book and asset, recorded_at, the balance after the entry, and how much it lowered the debt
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
        self.remember(entry, rows)
        self.rows, self.size, self.last, self.ended = rows, self.size + 1, at, entry["kind"] == "members"
        self.carrying = self.carrying and state(self._without_positions(rows.values())) != self.carried["state"]
        extend(self.edge, digest(entry))

    def _have(self):
        return {row["account"] for row in self.rows.values() if row["row"] == "balance"}

    def remember(self, entry, rows):
        """What later entries need of this one, besides the state."""
        for item in entry["names"]:
            if item["last"] is None:
                self.matters[item["name"]] = []
            if item["name"] in self.matters:
                self.matters[item["name"]].append(entry)
        for p in entry["postings"]:
            if p["account"].startswith("book:") and p["part"] == "free":
                key = p["account"][5:], p["asset_id"], p["exponent"]
                balance = int(rows.get(("balance", *(p[m] for m in KEYS["balance"])), {"delta": "0"})["delta"])
                self.debts.setdefault(key, []).append((entry["recorded_at"], balance, max(0, int(p["delta"]))))

    def chain(self, name):
        """The entries with this name, from the first one on. None of them can be missing."""
        found, row = self.matters.get(name, []), self.get("name", name)
        if not found or [next(n["last"] for n in e["names"] if n["name"] == name) for e in found] != [None, *(e["position"] for e in found[:-1])] or found[-1]["position"] != row.get("position"):
            raise Refused("EVIDENCE_MISSING", "an earlier entry with this name")
        return found

    def payment(self, record):
        """LDG-054: where a payment from outside stands, how much of it is left, and how much its owner owes for it. The entries with its name say so."""
        found = self.chain(record["name"])
        if digest(record) not in found[0]["records"]:
            raise Refused("NOT_AUTHORIZED", "this payment came in with another record")
        stands, left, owes = None, int(record["amount"]["amount"]), 0
        for entry in found:
            change = {}
            for p in entry["postings"]:
                change[p["account"], p["part"]] = change.get((p["account"], p["part"]), 0) + int(p["delta"])
            down = [place for place in PLACES if change.get(place, 0) < 0]
            if down:
                stands = down[0]
            elif len(entry["records"]) == 1:  # the owner paid a part of what it owes
                owes -= sum(x for x in change.values() if x > 0)
            elif stands == PLACES[0]:
                left -= min(left, change[stands])
            else:  # what went up in own is above the payment, and nobody here owes it
                left, owes = left - change.get(stands, 0), owes - change.get(("missing", "free"), 0) - change.get(PLACES[0], 0)
        return stands, left, owes

    def ordered(self, name):
        """LDG-058: what became of an order out: None while its amount is set aside, then its result, and at last left after it was refused."""
        found = self.chain(name)
        results = [r["result"] for e in found for r in e["results"] if r["type"] == "wwap.payment-result"]
        return None if len(found) == 1 else results[-1] if len(found) == 2 and results else "ended"

    def outside(self):
        """LDG-056: the two numbers for each asset, as the extension of a checkpoint states them."""
        sums = {}
        for row in self.rows.values():
            if row["row"] == "balance" and (row["account"], row["part"]) in (("reversible", "free"), ("missing", "free")):
                sums.setdefault((row["asset_id"], row["exponent"]), {"reversible": "0", "missing": "0"})[row["account"]] = str(-int(row["delta"]))
        return [{"asset_id": asset, "exponent": exponent, **both} for (asset, exponent), both in sorted(sums.items())]

    def overdue(self, other, at, seconds):
        """LDG-057: whether this book has waited too long for a part of what the other one owes."""
        begin = instant(at) - _seconds(seconds)
        for key, line in self.debts.items():
            before = [balance for when, balance, _ in line if when is None or instant(when) <= begin]
            if key[0] == other and before and -before[-1] - sum(paid for when, _, paid in line if when is not None and instant(when) > begin) > 0:
                return True
        return False

    def opens(self, entry):
        """LDG-052: the identities that get money and have no balance yet. A refund comes with the new receipt (TRD-042), and the account of its caller does not count."""
        have = self._have() | {r.get("caller") for r in entry.get("results", ()) if r["type"] == "wwap.receipt"}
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
        sums, names = {}, [n["name"] for n in entry["names"] if n["name"] != "pause"]
        outside = entry["kind"] == "post" and not entry["by"] and 1 <= len(names) <= len(entry["records"]) and any(n.startswith("outside:") for n in names)
        for p in entry["postings"]:
            key, change = ("balance", *(p[m] for m in KEYS["balance"])), int(p["delta"])
            sums[p["asset_id"], p["exponent"]] = sums.get((p["asset_id"], p["exponent"]), 0) + change
            new, other = int(rows.get(key, {"delta": "0"})["delta"]) + change, p["account"].startswith("book:")
            if other and p["part"] == "held" and entry["kind"] not in ("out", "pass", "taken", "back"):
                raise Refused("BINDING_MISMATCH", "money in transit moves only under section 10")
            if p["account"].startswith("old:") and change > 0 and entry["kind"] != "carry":
                raise Refused("BINDING_MISMATCH", "an account of an older ledger gets nothing new")
            if change < 0 and entry["kind"] == "post":
                if not entry["records"] or _is_identity(p["account"]) and p["part"] == "free" and not entry["by"] and not outside:
                    raise Refused("NOT_AUTHORIZED", "nothing says who allowed this")
            if entry["kind"] == "post" and not outside and (change < 0 and (p["account"], p["part"]) == ("own", "free") or p["account"] in OF_THE_KEEPER[1:]):
                raise Refused("NOT_AUTHORIZED", "money comes only from outside")
            floor = 0
            if other and p["part"] == "free":
                floor = -int(rows.get(("limit", p["account"][5:], p["asset_id"], p["exponent"]), {"amount": "0"})["amount"])
            unbounded = (p["account"], p["part"]) == ("own", "free") or p["account"] in OF_THE_KEEPER[1:]
            if change < 0 and new < floor and not unbounded:
                raise Refused("FUNDS_NOT_AVAILABLE")
            if len(str(abs(new))) > 38 or p["account"] in OF_THE_KEEPER[1:] and new > 0:
                raise Refused("BINDING_MISMATCH", "the result does not fit its encoding")
            rows.pop(key, None)
            if new:
                self._put(rows, "balance", {**{m: p[m] for m in KEYS["balance"]}, "delta": str(new)})
        if any(sums.values()):
            raise Refused("BINDING_MISMATCH", "the changes do not add up to zero")

    def _names(self, entry, rows):
        lowers = entry["kind"] in ("post", "out") and any(p["part"] == "free" and int(p["delta"]) < 0 for p in entry["postings"])
        if lowers and all((n["last"] is not None and not n["name"].startswith("outside:")) or n["name"] == "pause" for n in entry["names"]):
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
                _fit((len(to), 1), (any(not _is_identity(a) for a in to), False))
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
    return account not in OF_THE_KEEPER and not account.startswith(("book:", "old:"))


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
    """LDG-052, LDG-054 and LDG-057: what the rules of a book say about its next entry."""
    listed = lambda name, p: next((int(x["amount"]) for x in rules[name] if (x["asset_id"], x["exponent"]) == (p["asset_id"], p["exponent"])), 0)
    if entry["kind"] in ("in", "pass") and book.overdue(entry["from"]["book"], entry["recorded_at"], rules["owed_for_seconds"]):
        raise Refused("FUNDS_NOT_AVAILABLE", "the other book has owed for too long")
    for p in entry["postings"]:
        if entry["kind"] == "post" and (p["account"], p["part"]) == ("reversible", "free") and int(p["delta"]) < 0:
            now = sum(int(x[m]) for x in book.outside() if (x["asset_id"], x["exponent"]) == (p["asset_id"], p["exponent"]) for m in ("reversible", "missing"))
            if now - int(p["delta"]) > listed("reversible", p):
                raise Refused("FUNDS_NOT_AVAILABLE", "the record keeper takes no more of this risk")
    if _frees(entry):
        return
    at, opened, changes = instant(entry["recorded_at"]), book.opens(entry), [(p, int(p["delta"])) for p in entry["postings"]]
    if entry["by"]:
        others = [count for when, who, count in book.recent if who == book.who(entry) and count is not None and at - instant(when) < DAY]
        if len(others) + 1 > rules["entries_per_day"] or sum(others) + len(opened) > rules["accounts_per_day"]:
            raise Refused("BUSY", "enough for one day")
    if any(int(x["amount"]) > _listed([y for y in rules["limits"] if y["book"] == x["book"]], x) for x in entry["limits"]):
        raise Refused("NOT_AUTHORIZED", "a higher limit than the rules allow")
    if entry["kind"] in ("post", "in") and any(p["account"] in opened and 0 < change < listed("opens_with", p) for p, change in changes):
        raise Refused("BINDING_MISMATCH", "too little to open an account")
    if entry["kind"] in ("post", "out") and not any(_is_identity(p["account"]) and p["part"] == "held" for p, _ in changes):
        for p in (p for p, change in changes if _is_identity(p["account"]) and change < 0 and entry["by"]):
            if sum(c for q, c in changes if (q["account"], q["asset_id"], q["exponent"]) == ("own", p["asset_id"], p["exponent"])) != listed("prices", p):
                raise Refused("BINDING_MISMATCH", "not the price")


def check_order(order, book, writers):
    """LDG-031: whether a record that orders money has effect in this book. Returns the most that its signer pays for the entry."""
    named = order.get("extensions", {}).get("book/1")
    _fit((order.get("record_keeper", order["issuer"]) in writers, True), (named and named["book"], book), ("book/1" in order.get("critical_extensions", ()), True))
    return named["fee"]


def _neighbours(transfer, book):
    """LDG-027, LDG-050: the books on either side, with None for a missing neighbour."""
    way = [None, transfer["book"], *transfer["via"], transfer["to_book"], None]
    if book not in way:
        raise Refused("BINDING_MISMATCH", "this book is not on the way")
    place = way.index(book)
    return way[place - 1], way[place + 1]


def begins(record):
    """LDG-041: the name under which a record counts once, and the instant after which it cannot take effect any more. None when the record begins no matter."""
    kind = record["type"]
    if kind in ("wwap.payment", "wwap.transfer"):
        return name_of([kind, record["issuer"], record[kind[5:] + "_id"]]), record["expires_at"]
    if kind == "wwap.acceptance":
        return name_of([kind, record["audience"], record["caller"], record["operation_key"]]), None
    return {"wwap.paid-in": (record.get("name"), None), "wwap.entry": (digest(record), None)}.get(kind)


def _records(papers):
    """The records and entries in papers, without what else came with them, such as certificates."""
    return [r for r in papers.values() if isinstance(r, dict) and "type" in r]


def _may_refuse(book, entry, transfer, follows, papers, rules):
    """LDG-029: whether the limit, the rules, a debt that lasts too long or the next book leave no other way than to refuse this payment."""
    came = entry["from"]
    if book.overdue(came["book"], entry["recorded_at"], rules["owed_for_seconds"]):
        return True
    money = transfer["amount"]
    unit, amount = (money["asset_id"], money["exponent"]), int(money["amount"])
    has = lambda account, part: int(book.get("balance", account, part, *unit).get("delta", "0"))
    if has("book:" + came["book"], "free") - amount < -int(book.get("limit", came["book"], *unit).get("amount", "0")):
        return True
    if follows is None:
        return transfer["to_account"] in book.opens({"postings": [{"account": transfer["to_account"], "delta": "1"}]}) and amount < _listed(rules["opens_with"], money)
    known = [e for e in _records(papers) if e["type"] == "wwap.entry" and e["kind"] == "limit" and e["book"] == follows and any(x["book"] == book.name for x in e["limits"])]
    given = [_listed([x for x in e["limits"] if x["book"] == book.name], money) for e in sorted(known, key=lambda e: int(e["position"]))]
    return not given or has("book:" + follows, "free") + has("book:" + follows, "held") + amount > given[-1]


def check_papers(book, entry, papers, rules, doubt=False, unproven=(), writers=(), binding=False):
    """What an entry rests on. papers maps digests to signed records, to entries of other books whose certificate was checked, and to entries of this book. writers are those of the present term.
    doubt says that this member itself has a reason under LDG-024, LDG-046 or the document of the rules to refuse a payment of another book.
    unproven has the digests of records whose signature does not verify. A later book does not look at the signature of a transfer (LDG-027).
    binding says that the entry is covered or stands in a start. Then nothing that this member alone knows or lacks speaks against it (LDG-010, point 4)."""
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
        _check_post(book, entry, paper, rules, papers, writers, binding)
        if not entry["by"] and any(r["type"] in ("wwap.payment", "wwap.transfer", "wwap.close", "wwap.identity", "wwap.revocation") and not _goes_out(r) for r in (paper(name, False) for name in entry["records"])):
            raise Refused("BINDING_MISMATCH", "by does not name who caused this entry")
    if kind in ("post", "out"):
        _check_names(entry, [paper(name, False) for name in entry["records"]], rules)
    if kind in ("out", "in", "refused", "pass"):
        named = [paper(name, False) for name in entry["records"]]
        transfer = next((r for r in named if r["type"] == "wwap.transfer"), None)
        if transfer is None:
            raise Refused("BINDING_MISMATCH", "records does not name the order of the owner")
        me, money = book.name, transfer["amount"]
        before, follows = _neighbours(transfer, me)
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
        payment = [(p["part"], p["asset_id"], p["exponent"], p["delta"]) for p in sent["postings"] if p["account"] == "book:" + me]
        _fit((came["book"], before), (sent["book"], before), (sent["kind"], "out" if before == transfer["book"] else "pass"),
             (sent["to"] and (sent["to"]["book"], sent["to"]["sequence"], sent["to"]["account"]), (me, came["sequence"], transfer["issuer"])),
             (digest(transfer) in sent["records"], True), (payment, [("held", money["asset_id"], money["exponent"], money["amount"])]))
        if int(came["sequence"]) > int(book.get("book", came["book"]).get("open", ["0"])[-1]) and instant(entry["recorded_at"]) - instant(sent["recorded_at"]) <= MISSING_FOR:
            raise Refused("BINDING_MISMATCH", "an earlier payment is missing")
        if kind == "refused" and not doubt and not _may_refuse(book, entry, transfer, follows, papers, rules):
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
        if record["type"] in ("wwap.paid-in", "wwap.paid-out") or _goes_out(record):
            continue  # section 4.1 has its own steps and no price
        begun, order = begins(record), record["type"] in ("wwap.payment", "wwap.transfer")
        if begun and (order or lowers) and not (record["type"] == "wwap.entry" and entry["kind"] == "out"):
            _fit((begun[0] in names and names[begun[0]]["last"] is None, True))
            _fit((record["type"] == "wwap.acceptance" or names[begun[0]]["until"] == (begun[1] and max(begun[1], entry["recorded_at"])), True))
        if order and lowers:
            allowed = record if record["type"] == "wwap.transfer" else record.get("extensions", {}).get("book/1")
            _fit((allowed and allowed["book"], entry["book"]))
            if _listed(rules["prices"], record["amount"]) > int(allowed["fee"]):
                raise Refused("LIMIT_TOO_LOW", "the price is higher than the owner allowed")


def _goes_out(record):
    return record["type"] == "wwap.payment" and "pay-out/1" in record.get("extensions", {})


def _check_post(book, entry, paper, rules, papers, writers, binding=False):
    """LDG-005, LDG-054, LDG-055 and LDG-058: money from outside. LDG-028: a debt that was paid. LDG-041: a close without an acceptance."""
    changes = {(p["account"], p["part"], p["asset_id"], p["exponent"]): int(p["delta"]) for p in entry["postings"]}
    named, found = [n["name"] for n in entry["names"] if n["name"] != "pause"], [paper(name, False) for name in entry["records"]]
    if (any(account in OF_THE_KEEPER[1:] or (account, part) == ("own", "free") and change < 0 for (account, part, *_), change in changes.items())
            or any(r["type"] in ("wwap.paid-in", "wwap.paid-out") for r in found) or any(n.startswith("outside:") for n in named)):
        _check_outside(book, entry, found, named, changes, rules, papers, binding)
        return
    for record in found:
        if _goes_out(record):
            _check_order_out(book, entry, record, changes, rules, papers, writers, binding)
    for (account, *place), change in changes.items():
        if account.startswith("book:") and change < 0 and entry["records"]:
            _fit((len(entry["records"]), 1), (named, entry["records"]), (changes, {(account, *place): change, ("own", *place): -change}))
            theirs = paper(entry["records"][0])
            _fit((theirs["book"], account[5:]), (theirs["kind"], "post"), ([(p["part"], p["asset_id"], p["exponent"], int(p["delta"])) for p in theirs["postings"] if p["account"] == "book:" + book.name], [(*place, -change)]))
    for record in found:
        if record["type"] == "wwap.transfer":
            _fit((record["book"], book.name), (entry["postings"], []), (entry["recorded_at"] >= record["expires_at"], True))
        if record["type"] == "wwap.close":
            name = name_of(["wwap.acceptance", record["audience"], record["caller"], record["operation_key"]])
            item = next((n for n in entry["names"] if n["name"] == name), None)
            if item is None:
                raise Refused("BINDING_MISMATCH", "the close must name its operation")
            if item["last"] is None:
                _fit((instant(item["until"]) if item["until"] else None, instant(entry["recorded_at"]) + CLOSED_FOR))


def counted(records, not_accepted=()):
    """Leave out a record whose digest a reader cannot accept now (WIR-021). The same list for every check, including a later term."""
    blocked = set(not_accepted or ())
    return [record for record in records if not blocked or digest(record) not in blocked]


def _moves(money, *triples):
    """Postings as _check_post has them, from (account, part, change), with those for one place added up."""
    sums = {}
    for account, part, change in triples:
        key = (account, part, money["asset_id"], money["exponent"])
        sums[key] = sums.get(key, 0) + change
    return {key: change for key, change in sums.items() if change}


def _is_final(record, at):
    return record["reversible_until"] is not None and at >= record["reversible_until"]


def _saw(record, rules):
    """LDG-053: whether the witness of the account outside that the name shows signed this record."""
    return {"account": record["name"][len("outside:"):].partition("/")[0], "identity": record["issuer"]} in rules["witnesses"]


def _waiting(book, record, papers, rules, same=()):
    """LDG-054: whether a statement that this money left is known and not entered yet. It comes before every other step. same has the digests of all records about this payment."""
    who, same = record["account"] if record["type"] == "wwap.paid-in" else record["issuer"], {digest(record), *same}
    return _is_identity(who) and any(r["type"] == "wwap.paid-out" and r["for"] in same and (r["book"], r["account"]) == (book.name, who) and _saw(r, rules) and not book.get("name", r["name"])
                                     and all(r["amount"][m] == record["amount"][m] for m in ("asset_id", "exponent")) for r in _records(papers))


def _check_outside(book, entry, found, named, changes, rules, papers, binding=False):
    """One step of section 4.1. Its postings follow from the records of the witnesses and from the state. binding says that nothing which this member alone knows speaks against the entry."""
    came, left, orders = ([r for r in found if r["type"] == "wwap." + kind] for kind in ("paid-in", "paid-out", "payment"))
    fresh = [r for r in came + left if not book.get("name", r["name"])]
    if len(came + left + orders) != len(found) or not came + left or any(r["book"] != book.name for r in came + left) or not all(_saw(r, rules) for r in fresh + left):
        raise Refused("NOT_AUTHORIZED", "no witness of this book saw the money")
    stated = {}
    for r in () if binding else _records(papers):
        if r["type"] in ("wwap.paid-in", "wwap.paid-out"):
            if is_conflict(r, stated.setdefault((r["type"], r["issuer"], r["name"]), r), ()) and r["issuer"] in {f["issuer"] for f in fresh}:
                raise Refused("NOT_AUTHORIZED", "this witness contradicted itself")
    if any(n["last"] is None and book.get("name", n["name"]) for n in entry["names"]) or any(book.get("name", r["name"]) for r in left):
        raise Refused("NOT_CURRENT", "used before")
    _fit((entry["by"], None), ([n["until"] for n in entry["names"] if n["name"] != "pause"], [None] * len(named)))
    at = entry["recorded_at"]
    if left:
        _fit((len(left), 1), (len(found), 1 + (left[0]["for"] is not None)))
        _check_left(book, entry, left[0], (came + orders + [None])[0], named, changes)
        return
    if fresh:
        payments, possible = {}, []
        for r in fresh:
            payments.setdefault(r["name"], []).append(r)
        for same in payments.values():
            if len({r["issuer"] for r in same}) < rules["witnesses_needed"] or any(r[m] != same[0][m] for r in same for m in ("account", "amount", "reversible_until")):
                raise Refused("NOT_AUTHORIZED", "too few witnesses say the same")
            r = same[0]
            who, amount, ends = r["account"], int(r["amount"]["amount"]), _is_final(r, at)
            if who == "missing":
                amount = min(amount, -int(book.get("balance", "missing", "free", r["amount"]["asset_id"], r["amount"]["exponent"]).get("delta", "0")))
            known = [digest(x) for x in _records(papers) if x["type"] == "wwap.paid-in" and x["name"] == r["name"]]
            if binding:
                places = PLACES[:1 + _is_identity(who)] if ends else PLACES[1:] if _is_identity(who) else ()
            else:
                places = PLACES[1:2] if _waiting(book, r, papers, rules, known) else PLACES[:1] if ends else PLACES[1:] if _is_identity(who) else ()
            possible.append([_moves(r["amount"], (*place, -amount), (who, place[1], amount)) for place in places])
        total = {}
        for options in possible:
            for key, change in (options[0] if options else {}).items():
                total[key] = total.get(key, 0) + change
        good = len(payments) == 1 and changes in possible[0] or changes == total and all(o and all(key[:2] != PLACES[1] for key in o[0]) for o in possible)
        if len(fresh) != len(came) or not good or sorted(payments) != named:
            raise Refused("NOT_AUTHORIZED", "the witnesses saw something else")
        return
    _fit((len(came), 1), (named, [came[0]["name"]]))
    record = came[0]
    money, who, (stands, amount, owes) = record["amount"], record["account"], book.payment(record)
    from_held = [(who, "held", -amount), (who, "free", amount), ("reversible", "held", amount)] if stands == PLACES[1] else [("reversible", "free", amount)]
    ends, lends = _moves(money, ("own", "free", -amount), *from_held), _moves(money, ("reversible", "free", -amount), *from_held)
    back = -changes.get((who, "free", money["asset_id"], money["exponent"]), 0)
    if amount and stands != PLACES[0] and changes and changes in (ends, lends):
        if changes == ends and not _is_final(record, at) or not binding and _waiting(book, record, papers, rules, book.chain(record["name"])[0]["records"]):
            raise Refused("NOT_CURRENT", "the rail can still take it back, or did")
        _fit((changes == ends, _is_final(record, at)))
    else:
        needs = min(back, -int(book.get("balance", "missing", "free", money["asset_id"], money["exponent"]).get("delta", "0")))
        _fit((0 < back <= owes, True), (changes, _moves(money, (who, "free", -back), ("missing", "free", needs), ("own", "free", back - needs))))


def _check_left(book, entry, left, cause, named, changes):
    """LDG-055 and LDG-058: a witness saw money leave. cause is the payment that was taken back, the order of the owner, or None for any other loss."""
    amount, money, who = int(left["amount"]["amount"]), left["amount"], left["account"]
    lost = _moves(money, ("own", "free", amount), ("missing", "free", -amount))
    if cause is None:
        _fit((named, [left["name"]]), (changes, lost))
        return
    _fit((left["for"], digest(cause)), ((money["asset_id"], money["exponent"]), (cause["amount"]["asset_id"], cause["amount"]["exponent"])))
    if cause["type"] == "wwap.payment":
        name = name_of([cause["type"], cause["issuer"], cause["payment_id"]])
        _fit((who, cause["issuer"]), (money, cause["amount"]), ("pay-out/1" in cause.get("extensions", {}), True), (named, sorted([left["name"], name])))
        became = book.ordered(name) if book.get("name", name) else "ended"
        if became not in (None, "refused"):
            raise Refused("NOT_CURRENT", "nothing is set aside for this order")
        _fit((changes, lost if became else _moves(money, (who, "held", -amount), ("own", "free", amount))))
        _check_result(entry, cause, None if became else "booked")
        return
    stands, rest, _ = book.payment(cause)
    _fit((who, cause["account"]), (named, sorted([left["name"], cause["name"]])))
    part = min(amount, rest) if stands != PLACES[0] else 0
    falls = 0 if stands == PLACES[1] else min(part, int(book.get("balance", who, "free", money["asset_id"], money["exponent"]).get("delta", "0")))
    waits = part if stands == PLACES[1] else 0
    _fit((changes, _moves(money, (*stands, part), ("own", "free", amount - part), (who, "held", -waits), (who, "free", -falls), ("missing", "free", falls + waits - amount))))


def _check_result(entry, order, result):
    """LDG-058: the entry that ends an order has its result."""
    _fit(([(r["type"], r.get("payment_digest"), r["issuer"], r.get("result")) for r in entry["results"]], [("wwap.payment-result", digest(order), order["record_keeper"], result)] if result else []))


def _check_order_out(book, entry, record, changes, rules, papers, writers, binding=False):
    """LDG-058: the owner orders money out, or the record keeper says that it did not send it."""
    amount, name = int(record["amount"]["amount"]), name_of([record["type"], record["issuer"], record["payment_id"]])
    item = next((n for n in entry["names"] if n["name"] == name), None)
    _fit((item and item["until"], None), (item is None, False), (record["payee"], record["record_keeper"]), (record["for"], None))
    check_order(record, book.name, writers)
    if item["last"] is None:
        _fit((changes, _moves(record["amount"], (record["issuer"], "free", -amount), (record["issuer"], "held", amount))))
        _check_result(entry, record, None)
        if entry["recorded_at"] >= record["expires_at"]:
            raise Refused("NOT_CURRENT", "the order has expired")
        return
    _fit((entry["by"], None))
    if book.ordered(name) is not None or not binding and _waiting(book, record, papers, rules):
        raise Refused("NOT_CURRENT", "this order has ended, or its money has left")
    _fit((changes, _moves(record["amount"], (record["issuer"], "held", -amount), (record["issuer"], "free", amount))))
    _check_result(entry, record, "refused")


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


def named_in(record):
    """Everyone whom a book record names: writers, members, standby members and the keeper of an older ledger."""
    return {*record["writers"], *record["members"], *(record["standby"] or ()), *([record["carried"]["keeper"]] if record["carried"] else [])}


def _consent_statements(record, consents, old, working):
    _fit(*((item["book_record"], digest(record)) for item in consents))
    is_light = old is not None and light(old, record)
    if not is_light and set(working) & {digest(record), *map(digest, consents)}:
        raise Refused("NOT_AUTHORIZED", "this change needs identity keys")
    return is_light


def check_consents(record, consents, old=None, working=()):
    """LDG-001: everyone whom a book names agreed to this record. old is the book record before, if there is one. working has the digests of records that only a working key signed.
    LDG-059: a light replacement needs only the promoted member and a quorum of the present ones, and working keys are enough for it."""
    is_light = _consent_statements(record, consents, old, working)
    needed, agreed = set(record["members"]) - set(old["members"]) if is_light else named_in(record), {record["issuer"], *(item["issuer"] for item in consents)}
    if not needed <= agreed or is_light and len(agreed & set(old["members"])) < old["quorum"]:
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
    _fit((entry["book"], checkpoint.get("book", entry["book"])), (check_path(int(checkpoint["size"]), checkpoint["root"], int(entry["position"]), [core.unb64(t) for t in tiles]), digest(entry)))


def check_certificate(certificate, accepted, known=None, not_accepted=(), not_checked=(), working=()):
    """LDG-014. accepted is the name of the book that the reader trusts, and known is the newest book record that it has confirmed. Returns what is proven.
    not_accepted lists digests of statements the reader cannot accept now, not_checked those whose signature it cannot check at all, for example in a suite that it does not know, and working those that only a working key signed."""
    book, term, begin, rescued = certificate["book"], known, 0, []
    for part in certificate["terms"]:
        record = check_form(part["record"], "wwap.book")
        check_consents(record, part["consents"], term if part["proof"] else None, working)
        if part["proof"] is None:
            if record is not certificate["terms"][0]["record"] or digest(record) != accepted:
                raise Refused("NOT_AUTHORIZED", "not the first record of this book")
            _fit((accepted, book))
        else:
            if term is None:
                raise Refused("EVIDENCE_MISSING", "the term before is not known")
            if "old_cosigns" in part["proof"]:
                begin, took_part = check_rescue_proof(term, record, part["proof"], not_accepted, working)
                rescued.append({"term": record["term"], **shown_after_rescue(len(term["members"]), term["quorum"], took_part)})
                term = record
                continue
            _fit((record["rescue"], None))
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
    return {"term_record": digest(term), "size": head["size"], "root": head["root"], "entries": [item["entry"]["position"] for item in certificate["entries"]], **({"rescued": rescued} if rescued else {})}


# LDG-059 to LDG-061: standby members
KEPT = ("quorum", "standby_quorum", "ledger_version", "gather_seconds", "pulse_seconds", "silent_seconds", "keep_seconds", "replace_seconds", "rescue_seconds", "rules")


def light(old, new):
    """LDG-059, conditions 1 to 3: exactly one member gives its place to one standby member, and nothing else changes. check_form has the bounds of the standby members that stay."""
    if old["standby"] is None or new["standby"] is None or new["rescue"] is not None or any(old[m] != new[m] for m in KEPT):
        return False
    out, came = set(old["members"]) - set(new["members"]), set(new["members"]) - set(old["members"])
    if len(out) != 1 or len(came) != 1 or not came <= set(old["standby"]):
        return False
    return new["standby"] == [x for x in old["standby"] if x not in came] and new["writers"] == list(dict.fromkeys(min(came) if x in out else x for x in old["writers"]))


def silent(term, heard, at):
    """LDG-059: how long this member has been silent. heard has the instants that count for it: of the newest covered checkpoint and the newest turn for which it made a statement, and of the book record that brought it into members."""
    return instant(at) - instant(max(heard))


def replaceable(term, heard, at, forked=False, promoted=None):
    """LDG-059: whether a light replacement of this member is due. promoted says whether the member promoted last has confirmed a covered checkpoint of this term, and is None when the term did not begin with a light replacement."""
    after = _seconds(term["replace_seconds"])
    waits = promoted is False and instant(at) - instant(term["issued_at"]) < after
    return (forked or silent(term, heard, at) >= after) and not waits


def replaces_now(term, due):
    """LDG-059: which of the members that are due the writer may replace now. The first of writers signs each record of a light replacement, so it goes first."""
    return [term["writers"][0]] if term["writers"][0] in due else sorted(due)


def replacement(term, heard, at, ready, forked=False, promoted=None):
    """LDG-059: what the writer does about one member: which standby member it promotes, or None, and whether software warns the operators. ready has the standby members that are ready for this change."""
    spare = len(term["standby"]) > max(4, term["standby_quorum"])
    after = _seconds(term["replace_seconds"])
    late = forked or silent(term, heard, at) >= after
    return {"promotes": next((x for x in term["standby"] if x in ready), None) if spare and replaceable(term, heard, at, forked, promoted) else None,
            "warns": silent(term, heard, at) >= min(min(after / 3, DAY) + _seconds(term["pulse_seconds"]), after) or late and not spare}


def agrees_to_replace(old, new, heard, at, asked=None, answered=False, forked=False, promoted=None):
    """LDG-059: what a present member checks before it agrees with a working key. asked is when it sent the newest covered checkpoint to the member that goes, and answered whether that one replied or is known to live."""
    if not light(old, new):
        raise Refused("NOT_AUTHORIZED", "this change needs identity keys")
    if not replaceable(old, heard, at, forked, promoted):
        raise Refused("NOT_AUTHORIZED", "the member is not silent for long enough, or the one promoted last has to confirm first")
    if not forked and (answered or asked is None or instant(at) - instant(asked) < _seconds(old["silent_seconds"])):
        raise Refused("NOT_AUTHORIZED", "the member lives, or can still answer")


def check_rescue_record(halted, new, planned=None):
    """LDG-060 and LDG-061: the book record of a rescue. halted is the book record of the term that lost its quorum, and planned the entry of kind members at the end of `from`, if there is one."""
    if halted["standby"] is None:
        raise Refused("NOT_AUTHORIZED", "this term has no standby members")
    check_form(new, "wwap.book")
    _fit((new["book"], halted["book"] or digest(halted)), (new["previous"], digest(halted)), (new["term"], str(int(halted["term"]) + 1)))
    if planned:
        _fit((planned["records"], [digest(new)]))
        return
    _fit((new["rescue"] is None, False))
    took_part, group = set(new["rescue"]["old_members"]), {*halted["writers"], *halted["members"], *halted["standby"]}
    if len(took_part) < len(halted["members"]) - halted["quorum"] + 1 or not took_part <= set(halted["members"]):
        raise Refused("NOT_AUTHORIZED", "too few old members take part")
    if not {*new["writers"], *new["members"], *(new["standby"] or ())} <= group or new["rules"] != halted["rules"]:
        raise Refused("NOT_AUTHORIZED", "a rescue adds nobody and changes no rules")


def _lacking(error):
    """LDG-061: in a rescue a consent that is missing can still come."""
    return Refused("EVIDENCE_MISSING", "a consent is missing") if error.args[-1].endswith(("a consent is missing", "too few of the present members agree")) else error


def _stop_statements(halted, new, start, stops, working):
    for item in stops:
        _fit((item["statement"], "stop"), (item["subject"], digest(new)), (item["book"], new["book"]), (item["term"], halted["term"]), (item["size"], start["size"]), (item["root"], start["root"]))
        if item["issuer"] not in halted["members"] or digest(item) in working:
            raise Refused("NOT_AUTHORIZED", "not an old member, or a working key")
    if new["rescue"]:
        _fit((start, new["rescue"]["from"]), ({s["issuer"] for s in stops} <= set(new["rescue"]["old_members"]), True))


def check_stops(halted, new, start, stops, planned=False, not_accepted=(), working=(), code="EVIDENCE_MISSING"):
    """LDG-060 and LDG-014: the statements `stop` of old members for this record and this history. Returns how many old members made one."""
    _stop_statements(halted, new, start, stops, working)
    who = {item["issuer"] for item in counted(stops, not_accepted)}
    if planned:
        if len(who) < len(halted["members"]) - halted["quorum"] + 1:
            raise Refused("NOT_AUTHORIZED", "too few old members take part")
        return len(who)
    named = set(new["rescue"]["old_members"])
    if who != named:
        raise Refused(code, "a statement of an old member is missing")
    return len(who)


def _standby_votes(halted, new, start, statement, cosigns, not_accepted, working=()):
    """One accepted statement per person and round, all for the same record and history."""
    rounds = {}
    for item in cosigns:
        _fit((item["statement"], statement), (item["subject"], digest(new)), (item["book"], new["book"]), (item["term"], halted["term"]), (item["size"], start["size"]), (item["root"], start["root"]))
        if item["issuer"] not in halted["standby"] or statement == "rescue" and digest(item) in working:
            raise Refused("NOT_AUTHORIZED", "not a standby member, or a working key")
    for item in counted(cosigns, not_accepted):
        rounds.setdefault(int(item["epoch"]), {})[item["issuer"]] = item
    return rounds


def check_confirmed(halted, new, start, statement, cosigns, round=None, not_accepted=(), working=(), code="NOT_AUTHORIZED"):
    """LDG-061: enough standby members made this statement for this record in one round. Without round, the one with the most statements counts."""
    rounds = _standby_votes(halted, new, start, statement, cosigns, not_accepted, working)
    if max((len(who) for number, who in rounds.items() if round in (None, number)), default=0) < halted["standby_quorum"]:
        raise Refused(code, "too few standby members in one round")


def check_rescue_proof(halted, new, proof, not_accepted=(), working=()):
    """LDG-014: the proof that a term began by rescue. Returns the size of `from` and how many old members took part."""
    entry, stops = proof["entry"], proof["old_cosigns"]
    _fit((entry is None, new["rescue"] is not None), (proof["tiles"] is None, entry is None))
    check_rescue_record(halted, new, entry)
    start = {m: stops[0][m] for m in ("size", "root")} if entry else new["rescue"]["from"]
    if entry:
        _fit((entry["kind"], "members"), (int(entry["position"]), int(start["size"]) - 1), (entry["book"], new["book"]))
        check_entry_path(start, entry, proof["tiles"])
        if entry["recorded_at"] >= new["enter_by"]:
            raise Refused("NOT_CURRENT", "entered too late")
    number = check_stops(halted, new, start, stops, bool(entry), not_accepted, working, "NOT_AUTHORIZED")
    check_confirmed(halted, new, start, "rescue", proof["standby_cosigns"], None, not_accepted, working)
    return int(start["size"]), number


LIGHT_PURPOSE = {"wwap.book": "write-book", "wwap.book-consent": "cosign"}  # LDG-059: the purposes for a light replacement


# LDG-014 and LDG-021 as repaired: which signatures of a certificate need keys that count now
class Keys:
    """What one reader holds to check signatures: its clock, records of identities, delegations, revocations, and the digests that it recorded in time itself."""

    def __init__(self, at, identities=(), delegations=(), revocations=(), recorded=()):
        self.at, self.identities, self.delegations, self.revocations, self.recorded = at, list(identities), list(delegations), list(revocations), set(recorded)

    def _of(self, record, items, member="identity"):
        name = record[core.SIGNER.get(record["type"], "issuer")]
        return sorted((x for x in items if (x[member] or digest(x)) == name), key=lambda x: int(x.get("sequence", x.get("identity_sequence", "0"))))

    def now(self, record, identity=False):
        """WIR-021 for a statement that this reader sees for the first time, or one that it recorded in time. identity says that only identity keys count."""
        if digest(record) in self.recorded:
            return self.earlier(record, identity)
        mine = self._of(record, self.identities)
        if not mine:
            raise Refused("BINDING_MISMATCH", "no identity record of the signer")
        core.check_signer(record, core.identity_state(mine), self.at, () if identity else self._of(record, self.delegations), self._of(record, self.revocations))

    def earlier(self, record, identity=False):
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
            for item in [None] + [d for d in self._of(record, self.delegations) if not identity and d["identity_sequence"] == state["sequence"]]:
                try:
                    return core.check_signer(record, state, item["not_before"] if item else self.at, [item] if item else ())
                except Refused as error:
                    first = first or error
        raise first or Refused("BINDING_MISMATCH", "no identity record of the signer")

    def light(self, record):
        """LDG-059: a working key signed the book record or a consent of a light replacement. An accepted source recorded it in time."""
        first = None
        for item in self._of(record, self.delegations):
            try:
                core.check_record(item, "wwap.delegation")
                state = core.identity_state([x for x in self._of(record, self.identities) if int(x["sequence"]) <= int(item["identity_sequence"])])
                core._by_identity(item, state)
                good, _ = core._verified(record, {item["key"]["key_id"]: item["key"]})
                if not good:
                    raise Refused("SIGNATURE_INVALID")
                if LIGHT_PURPOSE[record["type"]] not in item["purposes"]:
                    raise Refused("NOT_AUTHORIZED", "purpose")
                return
            except Refused as error:
                first = error if first is None or error.code == "NOT_AUTHORIZED" else first
        raise first or Refused("NOT_AUTHORIZED", "no working key")

    def counts(self, record, identity=False):
        try:
            self.now(record, identity)
            return True
        except Refused:
            return False


def signed_in(certificate):
    """Every signed record of a certificate, and beside it whether it is a statement checkpoint of a head, or stop or rescue in the proof of a rescue."""
    proofs = [part["proof"] for part in certificate["terms"] if part["proof"]]
    heads = [proof["head"] for proof in proofs if "head" in proof] + [certificate["head"]]
    for part in certificate["terms"]:
        yield from ((record, False) for record in (part["record"], *part["consents"]))
    for proof in proofs:
        yield from ((record, True) for record in (*proof.get("old_cosigns", ()), *proof.get("standby_cosigns", ())))
    for head in heads:
        yield from ((record, False) for record in (head["checkpoint"], *((head["turn"]["record"], *head["turn"]["cosigns"]) if head["turn"] else ())))
        yield from ((record, True) for record in head["cosigns"])


def check_signed_certificate(certificate, accepted, known, keys, not_accepted=()):
    """The reader goes forward. In each head a quorum of statements checkpoint counts with present keys, others are left out. This quorum is a source under WIR-021 for all that its members had to check first.
    not_accepted is the same list as everywhere else: digests the reader cannot accept now. For the statements of a rescue only identity keys count.
    A book record or a consent that only a working key signed counts for a light replacement alone (LDG-059)."""
    check_form(certificate, "wwap.certificate")
    left, unknown, working = set(not_accepted), set(), set()
    for record, counted_now in signed_in(certificate):
        if counted_now:
            if not keys.counts(record, record["statement"] in ("stop", "rescue")):
                left.add(digest(record))
        elif record["type"] == "wwap.cosign":  # a statement turn: those that the reader can check are enough when they are a quorum
            try:
                keys.earlier(record)
            except Refused:
                unknown.add(digest(record))
        else:
            try:
                keys.earlier(record)
            except Refused:
                if record["type"] not in LIGHT_PURPOSE or not keys._of(record, keys.delegations):
                    raise
                keys.light(record)
                working.add(digest(record))
    return check_certificate(certificate, accepted, known, left, unknown, working)


def later_start(told, record):
    """LDG-026: a later wwap.book record from which a reader starts. told is its digest from the source of the name, or from the user."""
    _fit((digest(check_form(record, "wwap.book")), told))
    return record


def keep_statement(record, covered):
    """LDG-021: whether an old member gives its statement for this checkpoint with its identity keys. covered says that it holds the proof that the checkpoint ended the term. Epoch and instant do not matter."""
    return covered and record["statement"] == "checkpoint"



def check_change(old, new, entry, history, consents, ready, not_accepted=(), working=()):
    """LDG-020: what a present member checks before it confirms the end of its term. history is the one before the entry, and working has the digests of records that only a working key signed."""
    check_form(new, "wwap.book")
    _fit((new["book"], entry["book"]), (new["previous"], digest(old)), (new["term"], str(int(old["term"]) + 1)), (entry["records"], [digest(new)]), (new["rescue"], None))
    if entry["recorded_at"] >= new["enter_by"]:
        raise Refused("NOT_CURRENT", "entered too late")
    consents, ready = counted(consents, not_accepted), counted(ready, not_accepted)
    check_consents(new, consents, old, working)
    if len(set(old["members"]) & {new["issuer"], *(c["issuer"] for c in consents)}) < old["quorum"]:
        raise Refused("NOT_AUTHORIZED", "too few of the present members agree")
    _check_ready(new, history, ready, set(old["members"]) if light(old, new) else ())


def _ready_statements(new, history, ready):
    first = {"book": new["book"], "term": new["term"], "epoch": "0"}
    for item in ready:
        _fit((item["statement"], "ready"), (item["subject"], digest(new)), *((item[m], first[m]) for m in first))
        if history is not None:
            _fit((item["size"], history["size"]), (item["root"], history["root"]))


def _check_ready(new, history, ready, stay=()):
    """LDG-020, points 3 and 4: every new member holds this history, and enough of them have checked all of it. stay has those that need no new statement (LDG-059)."""
    _ready_statements(new, history, ready)
    if not set(new["members"]) - set(stay) <= {item["issuer"] for item in ready}:
        raise Refused("EVIDENCE_MISSING", "a new member is not ready")
    if len({item["issuer"] for item in ready if item["issuer"] in new["members"] and item["ready_from"] == {"held": "0", "checked": "0"}}) < new["quorum"]:
        raise Refused("NOT_AUTHORIZED", "too few of the new members have checked every entry")


def older_entry(head, present, tiles, term=None, not_accepted=()):
    """LDG-023: what a service does with an entry that an older term or epoch certified. present is a covered checkpoint of the present one, or None."""
    if term is not None:
        head = check_head(head, term, head["checkpoint"]["book"], not_accepted)
    if present is None:
        return "wait"
    if present["book"] != head["book"]:
        raise Refused("BINDING_MISMATCH", "checkpoint of another book")
    if (int(present["term"]), int(present["epoch"])) < (int(head["term"]), int(head["epoch"])):
        return "wait"
    if int(present["size"]) < int(head["size"]):
        return "wait"
    if beginning(int(present["size"]), present["root"], tiles, int(head["size"])) != head["root"]:
        raise Refused("BOOK_CONFLICT")
    return "act"


def is_conflict(first, second, tiles, term=None, not_accepted=(), start=None):
    """LDG-024: whether two proven statements of one book contradict each other, and LDG-053: whether two statements of a witness do. For two checkpoints, tiles is the path of the last entry of the shorter history in the longer one.
    start is the history in the statements `stop` of a rescue that completed a planned change, because its record does not have it."""
    if term is not None:
        try:
            for item in (first, second):
                _agreed(item["record"], item["cosigns"], term, "turn", item["record"]["start"], not_accepted)
        except Refused:
            return False
        first, second = first["record"], second["record"]
    if first["type"] in ("wwap.paid-in", "wwap.paid-out"):
        same = lambda *members: all(first[m] == second[m] for m in members)
        return same("type", "issuer", "name") and not same("book", "account", "amount", "reversible_until" if first["type"] == "wwap.paid-in" else "for")
    if first["book"] != second["book"]:
        raise Refused("BINDING_MISMATCH", "statements of different books")
    if second["type"] == "wwap.book":
        first, second = second, first
    if first["type"] == "wwap.entry":
        return first["position"] == second["position"] and digest(first) != digest(second)
    if first["type"] == "wwap.turn":
        return (first["term"], first["epoch"]) == (second["term"], second["epoch"]) and digest(first) != digest(second)
    if first["type"] == "wwap.book":  # a valid rescue
        record, other = first, second
        if other["type"] == "wwap.book":
            return record["term"] == other["term"] and digest(record) != digest(other)
        if other["type"] == "wwap.entry":
            return other["kind"] == "members" and other["records"] != [digest(record)]
        start = record["rescue"]["from"] if record["rescue"] else start
        if start is None:
            raise Refused("EVIDENCE_MISSING", "the statements stop of this rescue")
        return int(other["term"]) == int(record["term"]) - 1 and (int(other["size"]) > int(start["size"]) or beginning(int(start["size"]), start["root"], tiles, int(other["size"])) != other["root"])
    short, long = sorted((first, second), key=lambda c: int(c["size"]))
    return beginning(int(long["size"]), long["root"], tiles, int(short["size"])) != short["root"]


def stops(first, second, tiles, term, book_term=None, not_accepted=(), rescued=(), start=None, covered_in=None):
    """LDG-024: whether the reader refuses new statements of the book because of these two. term is the newest one that it had confirmed before, and rescued has the terms that ended through a rescue."""
    if not is_conflict(first, second, tiles, book_term, not_accepted, start):
        return False
    records = (first["record"], second["record"]) if book_term is not None else (first, second)
    of = [str(int(x["term"]) - (x["type"] == "wwap.book")) for x in records if "term" in x]  # a rescue belongs to the term that it ended
    if all(record["type"] == "wwap.entry" for record in records):
        if covered_in is None and term == "0":
            return True
        if not covered_in or len(covered_in) != 2:
            raise Refused("EVIDENCE_MISSING", "the two covering checkpoints")
        of = covered_in
    return all(int(x) >= int(term) or x in rescued for x in of)


def compare_heads(relied, shown, waits=False):
    """LDG-046: what follows from the heads that holders show. relied is the covered checkpoint on which this book relied, tiles the path of the last entry of the shorter history in the longer one, and waits says that a large credit depends on it."""
    for item in shown:
        if is_conflict(relied, item["checkpoint"], [core.unb64(t) for t in item["tiles"]]):
            raise Refused("BOOK_CONFLICT")
    if waits and len({item["holder"] for item in shown}) < 2:
        return "wait"
    return "go on" if any(int(item["checkpoint"]["size"]) >= int(relied["size"]) for item in shown) else "tell the user"


def to_list(records, terms, faults=(), proofs=(), extended=True):
    """LDG-047: which of these records a public list of one book keeps, as positions. terms has the known book records by term, and faults the positions of records that prove a fault.
    proofs has a list of positions for each covered checkpoint: the checkpoint, and the statements and the turn that prove it. extended says whether the newest of them extends the others."""
    newest = {}
    order = lambda record, number: (int(record["term"]), int(record["epoch"]), int(record.get("start", record)["size"]), record["issued_at"], number)
    for number, record in enumerate(records):
        if record["type"] == "wwap.book-consent":
            term = next((x for x in terms.values() if digest(x) == record["book_record"]), None)
            if term and record["issuer"] in named_in(term) | set(next((x["members"] for x in terms.values() if digest(x) == term["previous"]), ())):
                kind, place = (record["type"], record["issuer"]), (int(term["term"]), 0, 0, record["issued_at"], number)
                newest[kind] = max(newest.get(kind, place), place)
            continue
        statement, term = record["type"] == "wwap.cosign", terms.get(record["term"])
        signer = record["issuer" if statement else "writer"]
        if term and signer in (term["standby" if record["statement"].startswith("rescue") else "members"] or () if statement else term["writers"]):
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
        if entry["since"] is not None and instant(date) + grace(term, quoted) >= instant(entry["since"]):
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


def _complete_reply(shown, start, by_pos, papers, from_size):
    """Whether pooled entries and papers supply everything needed after the covered checkpoint for start."""
    size = int(start["size"])
    if any(p not in by_pos for p in range(from_size, size)):
        return False
    need = [by_pos[p] for p in range(from_size, size)]
    turn_digest = digest(shown["turn"]["record"]) if shown.get("turn") else None
    for item in need:
        if any(name not in papers and name != turn_digest for name in item["records"]):
            return False
        if item["kind"] == "members" and not {"consents", "ready"} <= papers:
            return False
    if all(p in by_pos for p in range(size)) and root([digest(by_pos[p]) for p in range(size)]) != start["root"]:
        return False
    return True


def next_start(replies, tried, term, book, not_accepted=(), base=()):
    """REPAIR of LDG-016: from several replies and what the writer has tried, return the next start to try or None.
    Statements in not_accepted still count here (LDG-016: also with keys that have ended since)."""
    del not_accepted
    pooled, all_papers = {}, set()
    local = {int(e["position"]): e for e in base if e["book"] == book}
    for shown in replies:
        for entry in shown.get("entries") or ():
            if entry["book"] == book:
                at = int(entry["position"])
                if pooled.setdefault(at, entry) != entry:
                    pooled[at] = None
        for name, paper in (shown.get("papers") or {}).items():
            if name in ("consents", "ready") and paper:
                all_papers.add(name)
            elif isinstance(paper, dict) and "type" in paper and "version" in paper and digest(paper) == name:
                all_papers.add(name)
    shared = {p: e for p, e in pooled.items() if e is not None}
    covered_by_size, candidates = [], []
    for shown in replies:
        # Fill gaps only from unambiguous copies. Keep the writer's own prefix.
        own = {int(e["position"]): e for e in shown.get("entries") or () if e["book"] == book}
        entries = shared | own | local
        # Only a proven checkpoint can stand in for its prefix of entries.
        covered = proven_start({"covered": shown.get("covered")}, term, book)
        from_size = covered[1] if covered else 0
        for kind in ("turn", "confirmed", "covered"):
            proven = covered if kind == "covered" else proven_start({kind: shown.get(kind)}, term, book)
            if proven and _complete_reply(shown, proven[2], entries, all_papers, from_size):
                candidates.append(proven)
                if kind == "covered":
                    cp = shown["covered"]["checkpoint"]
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

    def __init__(self, identity, record, line=(), covered=None, carried=None, forked=(), made=(), not_accepted=(), halted=None):
        covered = record["rescue"]["last_covered"] if record["rescue"] else covered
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
        self.turn_proofs = {}  # LDG-036: statements may come with different copies of one turn
        self.begun = None if not halted else halted["issued_at"] if record["rescue"] else line[-1]["recorded_at"]  # LDG-019: what c is in a term that began by rescue, before anything of the book was covered
        self.stopped, self.rescue = None, None  # LDG-060: the history and the epoch for which it signed `stop`. LDG-021: the book record and the history of the valid rescue that ended this term
        self.since, self.base = record["issued_at"], record["writers"][0]  # when and after whom the times of LDG-016 began. A planned turn does not change them

    def _line(self, history, entries, papers=None):
        """The entries of this history: those that the member holds, continued by those that were sent, now or with an earlier copy."""
        # LDG-036. Even a copy with missing entries can carry a needed record.
        if papers:
            self._keep_papers(papers)
        name, size = history["root"], int(history["size"])
        received = self.came.setdefault((size, name), {})
        for entry in entries:
            check_form(entry, "wwap.entry")
            position = int(entry["position"])
            _fit((entry["book"], self.book), (position < size, True))
            received[position] = deepcopy(entry)
        combined = dict(enumerate(self.starts.get(name, self.line)[:size]))
        combined.update(received)
        if len(combined) != size:
            raise Refused("EVIDENCE_MISSING", "entries")
        line = [combined[i] for i in range(size)]
        if root([digest(e) for e in line]) != name:
            raise Refused("BINDING_MISMATCH" if received else "EVIDENCE_MISSING", "the entries do not give this root")
        return line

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
        known = (self.covered or self.begun, self.before or self.begun or self.before)
        return [max(self.line[self.begin - 1]["recorded_at"] if c in self.ended else c, paused) for c in known if c is not None]

    def _replay(self, line, known, checkpoint=None, not_accepted=()):
        """LDG-010, points 3 to 5. Entries behind the known ones are new. Those that are final keep their instants."""
        issued_at = checkpoint and checkpoint["issued_at"]
        book, start, paused = Book(self.book, self.carried), self.turn and int(self.turn["start"]["size"]), ""
        papers = self.papers
        for number, entry in enumerate(line):
            if number >= known:
                if book.ended:
                    raise Refused("EPOCH_ENDED", "the term has ended")
                check_form(entry, "wwap.entry")
                binding = not issued_at or number < int(self.final["size"])
                other = (entry["from"] or entry["to"] or {}).get("entry")
                if other and other in papers.get("certificates", ()):
                    cert = check_form(papers["certificates"][other], "wwap.certificate")
                    check_certificate(cert, cert["book"], not_accepted={*self.not_accepted, *not_accepted} if not binding else ())
                    found = {digest(item["entry"]): item["entry"] for item in cert["entries"]}
                    _fit((other in found, True))
                    papers = {**papers, **found}
                check_papers(book, entry, papers, self.term["rules"], writers=self.term["writers"], doubt=binding, binding=binding)
                check_rules(book, entry, self.term["rules"])
                if entry["kind"] == "members":
                    new = papers.get(entry["records"][0]) if entry["records"] else None
                    if new is None:
                        raise Refused("EVIDENCE_MISSING", "the next book record")
                    check_change(self.term, new, entry, {"size": str(book.size), "root": book.root}, papers.get("consents", ()), papers.get("ready", ()), not_accepted, papers.get("working", ()))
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

    def _open(self):
        """LDG-021 and LDG-060: after `stop`, or when a rescue ended its term, a member makes no ordinary statement for this term."""
        if self.stopped or self.rescue:
            raise Refused("EPOCH_ENDED", "the term has ended")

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
        self._open()
        if ("seen", digest(record)) in self.said and not self._over(record):
            return self._say("seen", record)
        self._of_present_epoch(record)
        size, kept = int(record["size"]), max(self.confirmed, self.seen)
        if size <= kept and root([digest(e) for e in self.line[:size]]) != record["root"]:
            raise Refused("BOOK_CONFLICT")
        if size < max(kept, int(self.final["size"])):
            raise Refused("NOT_CURRENT", "shorter than what this member has seen or knows to be covered")
        line = self._line(record, list(entries), papers)
        if not self._same(line, kept) or root([digest(e) for e in line[:int(self.final["size"])]]) != self.final["root"]:
            raise Refused("BOOK_CONFLICT")
        book = self._replay(line, kept, record)
        age = instant(at) - instant(record["issued_at"])
        alive = self.term["standby"] is not None and self.head is not None and digest(record) == digest(self.head["checkpoint"]) and age <= _seconds(self.term["replace_seconds"])  # LDG-059: a sign of life
        if age < -SKEW or age > SKEW and not alive:
            raise Refused("NOT_CURRENT", "clock")
        _fit((book.state(), record["state"]), (record.get("extensions", {}).get("outside/1", []), book.outside()))
        self.line, self.seen = line, size
        return self._say("seen", record)

    def show(self, record, cosigns, not_accepted=(), at=None):
        """LDG-040: the writer shows which members have seen the checkpoint. at is the clock of the member, and issued_at of its statement. Without it both are the instant of the checkpoint."""
        self._open()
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
        if self.rescue and not old:
            start, size = self.rescue["from"], int(record["size"])
            if size > int(start["size"]) or root([digest(e) for e in self.line[:size]]) != record["root"]:
                raise Refused("BOOK_CONFLICT", "LDG-024: a covered history that the rescue left out")
            raise Refused("EPOCH_ENDED", "the term has ended")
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
        self._open()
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
        saved = self.turn_proofs.setdefault(digest(record), {})
        saved.update((digest(item), item) for item in counted(proof, not_accepted))
        proof = saved.values()  # eligibility is checked again for this attempt
        line = None if size == self.confirmed and root([digest(e) for e in self.line[:size]]) != record["start"]["root"] else self._line(record["start"], list(entries), papers)
        if line is None or not self._same(line, self.confirmed):
            raise Behind(self.holds())
        if record["last_covered"] != self.covered and not self._proven_covered(record["last_covered"], line, proof, self.papers, not_accepted):
            raise Refused("EVIDENCE_MISSING", "the covered checkpoint of this instant")
        if size > self.confirmed and record["start"] != self.final and not self._proven(record["start"], proof, not_accepted):
            raise Refused("EVIDENCE_MISSING", "nothing shows that an honest member has checked this start")
        self._replay(line, self.confirmed, not_accepted=not_accepted)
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
        del self.turn_proofs[digest(record)]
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
        self.line, self.given = self._line(record["start"], list(entries), papers), {}
        self.proof, self.valid = None, {"record": record, "cosigns": counted(cosigns, not_accepted)}
        self.turn, self.epoch, self.writer = record, int(record["epoch"]), record["writer"]
        self.promised, self.confirmed = max(self.promised, self.epoch), int(record["start"]["size"])
        self.seen, self.covered, self.final = self.confirmed, record["last_covered"], record["start"]
        self.before = None
        if record["reason"] != "planned":
            self.since, self.base = record["issued_at"], self.writer


    def _from(self, start, entries, papers, proof=(), not_accepted=(), change=None):
        """LDG-060, points 2 and 3, and LDG-061, point 3: the entries of `from`, and the entry of kind members at its end, if there is one."""
        size, final = int(start["size"]), int(self.final["size"])
        if size < max(self.confirmed, final) or size == self.confirmed and root([digest(e) for e in self.line[:size]]) != start["root"]:
            raise Behind(self.holds())
        line = self._line(start, list(entries), papers)
        if not self._same(line, self.confirmed) or root([digest(e) for e in line[:final]]) != self.final["root"]:
            raise Behind(self.holds())
        if self.stopped and self.epoch <= self.stopped["epoch"] and (size < int(self.stopped["size"]) or root([digest(e) for e in line[:int(self.stopped["size"])]]) != self.stopped["root"]):
            raise Behind(self.holds())
        if proof is not None and size > max(self.confirmed, self.begin) and start != self.final and not self._proven(start, proof, not_accepted):
            raise Refused("EVIDENCE_MISSING", "nothing shows that an honest member has checked this history")
        if change is not None:
            record, consents, ready, incoming, working = change
            before = {"size": str(size - 1), "root": root([digest(e) for e in line[:-1]])}
            _ready_statements(record, before, incoming)
            matches = [s for s in ready if (s["size"], s["root"]) == (before["size"], before["root"])]
            self._keep_papers({"consents": consents, "ready": matches, "working": working})
        try:
            book = self._replay(line, self.confirmed, not_accepted=not_accepted)
        except Refused as error:
            raise _lacking(error)
        for head in (papers or {}).values():  # a covered checkpoint of exactly this history states what the entries give
            if isinstance(head, dict) and head.get("type") == "wwap.checkpoint" and (head["size"], head["root"]) == (start["size"], start["root"]):
                _fit((book.state(), head["state"]))
        return line, line[-1] if size > self.begin and line[-1]["kind"] == "members" else None

    def _in_time(self, record, at, last_covered=None):
        """LDG-060, point 1, and LDG-061, point 1: a rescue comes no earlier than rescue_seconds after the newest covered checkpoint."""
        if instant(at) - instant(max(self.covered or "", last_covered or "") or self.term["issued_at"]) < _seconds(self.term["rescue_seconds"]) or instant(record["issued_at"]) - instant(at) > SKEW:
            raise Refused("NOT_CURRENT", "too early for a rescue, or an instant from the future")

    def _fits(self, record, start, planned):
        """LDG-061, points 1 to 3."""
        check_rescue_record(self.term, record, planned)
        if not planned:
            _fit((record["rescue"]["from"], start), ((record["rescue"]["last_covered"] or "") >= (self.covered or ""), True))

    def ask_stop(self, record, start, at, person, entries=(), papers=None, proof=(), not_accepted=()):
        """LDG-060: somebody proposes a rescued book record that continues from start. person says whether a person at this member confirmed exactly this record."""
        if ("stop", digest(record)) in self.said:
            expected = record["rescue"]["from"] if record["rescue"] else self.stopped
            _fit((start, {m: expected[m] for m in ("size", "root")}))
            return self._say("stop", record)
        if self.term["standby"] is None:
            raise Refused("NOT_AUTHORIZED", "this term has no standby members")
        if self.rescue:
            raise Refused("EPOCH_ENDED", "a valid rescue has ended the term")
        self._in_time(record, at)
        line, planned = self._from(start, entries, papers, proof, not_accepted)
        self._fits(record, start, planned)
        if not planned:
            _fit((self.me in record["rescue"]["old_members"], True))
        if not person:
            raise Refused("BUSY", "no person has confirmed this record")
        self.stopped, self.starts[start["root"]] = {**start, "epoch": self.epoch}, line
        return self._say("stop", record)

    def rescued(self, record, consents, proof, entries=(), not_accepted=(), working=()):
        """LDG-021: the certificate of a rescue arrives. It ends the term, unless this member knows a covered history that the rescue left out."""
        check_consents(record, consents, self.term, working)
        size, _ = check_rescue_proof(self.term, record, proof, not_accepted, working)
        start = {m: proof["old_cosigns"][0][m] for m in ("size", "root")}
        if self.rescue and digest(record) != digest(self.rescue["record"]) or int(self.final["size"]) > size:
            raise Refused("BOOK_CONFLICT", "LDG-024: another rescue, or a covered history that this one left out")
        line = self._line(start, list(entries))
        if root([digest(e) for e in line[:int(self.final["size"])]]) != self.final["root"]:
            raise Refused("BOOK_CONFLICT", "LDG-024: a covered history that the rescue contradicts")
        self.line, self.rescue = line, {"record": record, "from": start}
        return str(size)


class LaterRound(Refused):
    """LDG-061: the answer to a round that has gone by has the round that this standby member knows."""

    def __init__(self, number):
        super().__init__("EPOCH_ENDED", "a higher round, or another record in this one")
        self.round = str(number)


class Standby(Member):
    """What one standby member of a term signs when the term has lost its quorum. It holds a copy of the book, up to the newest covered checkpoint that it knows."""

    def __init__(self, identity, record, line=(), covered=None, **k):
        super().__init__(identity, record, line, covered, **k)
        self.begin = max((n + 1 for n, e in enumerate(line) if e["kind"] == "members"), default=0)
        self.round, self.seen_record, self.seen_start = None, None, None
        self.seen_votes = []
        self.proposals = {}
        self.locked, self.lock_proof = None, None

    def note(self):
        """LDG-011: what this standby member writes elsewhere before a statement leaves."""
        return {"rescue_round": None if self.round is None else str(self.round), "rescue_seen": self.seen_record, "rescue_locked": self.locked}

    def _round(self, record, number, at):
        if self.term["standby"] is None or self.me not in self.term["standby"]:
            raise Refused("NOT_AUTHORIZED", "not a standby member of this term")
        if self.rescue:
            raise Refused("EPOCH_ENDED", "a valid rescue has ended the term")
        if instant(at) < instant(self.term["issued_at"]) + number * _seconds(self.term["silent_seconds"]):
            raise Refused("NOT_CURRENT", "this round has not begun")
        if self.round is not None and (number < self.round or number == self.round and digest(record) != self.seen_record):
            raise LaterRound(self.round)

    def _collect(self, record, start, key, sent, not_accepted, working):
        """LDG-036: collect evidence for one proposal, never a pending confirmation."""
        _, name, _, _ = key
        saved = self.proposals.get(key, ((), (), (), ()))
        parts = [list({digest(c): c for c in counted([*old, *sent], not_accepted)}.values())
                 for old, sent in zip(saved, sent)]
        stops, consents, ready, seen = parts
        # Check each part even if others are missing. A wrong statement must not block a later copy.
        _stop_statements(self.term, record, start, stops, working)
        _ready_statements(record, start if record["rescue"] else None, ready)
        _consent_statements(record, consents, self.term, working)
        if self.locked and self.locked["book_record"] != name:
            later = [c for c in seen if int(c["epoch"]) > int(self.locked["round"])]
            try:
                votes = _standby_votes(self.term, record, start, "rescue-seen", later, not_accepted)
            except Refused:
                raise Behind(self.lock_proof)
            if not any(len(group) >= self.term["standby_quorum"] for group in votes.values()):
                self.proposals[key] = deepcopy(parts)
                raise Behind(self.lock_proof)
        self.proposals[key] = deepcopy(parts)
        return stops, consents, ready

    def propose(self, record, number, proposer, start, at, person, stops=(), consents=(), ready=(), entries=(), papers=None, seen=(), not_accepted=(), working=()):
        """LDG-061: the proposer of a round asks for `rescue-seen`. seen has such statements for this record from an earlier round (point 2). person is as in ask_stop."""
        self._round(record, number, at)
        name, standby = digest(record), self.term["standby"]
        if number == self.round:
            _fit((start, self.seen_start))
        if proposer != standby[number % len(standby)]:
            raise Refused("NOT_AUTHORIZED", "this round belongs to another standby member")
        self._in_time(record, at, record["rescue"] and record["rescue"]["last_covered"])
        key = number, name, start["size"], start["root"]
        sent = stops, consents, ready, seen
        stops, consents, ready = self._collect(record, start, key, sent, not_accepted, working)
        change = None if record["rescue"] else (record, consents, ready, sent[2], working)
        line, planned = self._from(start, entries, papers, None, not_accepted, change)
        self._fits(record, start, planned)
        check_stops(self.term, record, start, stops, bool(planned), working=working)
        try:
            check_consents(record, consents, self.term, working)
        except Refused as error:
            raise _lacking(error)
        before = {"size": str(len(line) - 1), "root": root([digest(e) for e in line[:-1]])} if planned else start
        _check_ready(record, before, self.papers["ready"] if planned else ready,
                     self.term["members"] if light(self.term, record) else ())
        if not person and ("rescue-seen", name) not in self.said:
            raise Refused("BUSY", "no person has confirmed this record")
        if self.round != number:
            self.seen_votes = []
            self.proposals = {k: v for k, v in self.proposals.items() if k[0] > number or k == key}
        self.round, self.seen_record, self.seen_start = number, name, deepcopy(start)
        self.starts[start["root"]] = line
        return self._say("rescue-seen", record)

    def confirm(self, record, number, start, at, seen, not_accepted=()):
        """LDG-061: the proposer shows the statements `rescue-seen` of this round and asks for `rescue`."""
        self._round(record, number, at)
        if number != self.round:
            raise Refused("EVIDENCE_MISSING", "this standby member has not checked it")
        _fit((start, self.seen_start))
        votes = _standby_votes(self.term, record, start, "rescue-seen", [*self.seen_votes, *seen], not_accepted)
        current = votes.get(number, {})
        self.seen_votes = deepcopy(list(current.values()))
        if self.me not in current or len(current) < self.term["standby_quorum"]:
            raise Refused("EVIDENCE_MISSING", "not enough current votes including this member")
        self.locked = {"round": str(number), "book_record": digest(record)}
        self.lock_proof = {"record": deepcopy(record), "cosigns": self.seen_votes}
        return self._say("rescue", record)


def replace_note(accepted, place, wanted, answer="known", reached=True):
    """LDG-011: one replace, or the read after a lost answer. The signature may leave only when this says so. accepted is the last note written or accepted, or null before the first. answer is "lost" or "known". reached is false when the place cannot be reached."""
    if not reached:
        return {"leaves": False, "place": place}
    # After a lost answer, place is what a fresh read returned. The same test applies.
    if place in (accepted, wanted):
        return {"leaves": True, "place": wanted}
    return {"leaves": False, "place": place}


def _older_note(a, b):
    """LDG-011: whether note a is older than note b: something in it is lower or shorter and nothing is higher or longer. The epochs count only in the same term, and the histories only with the same epoch."""
    if a["term"] != b["term"]:
        return int(a["term"]) < int(b["term"])
    pairs = [(int(a[m]), int(b[m])) for m in ("epoch", "promised")]
    if a["epoch"] == b["epoch"]:
        pairs += [(int(a[h]["size"]), int(b[h]["size"])) for h in ("confirmed", "seen")]
    if a["epoch"] == b["epoch"] or None in (a["stopped"], b["stopped"]):
        pairs.append(tuple(-1 if x["stopped"] is None else int(x["stopped"]["size"]) for x in (a, b)))
    pairs.append(tuple(-1 if x["rescue_round"] is None else int(x["rescue_round"]) for x in (a, b)))
    pairs.append(tuple(-1 if x["rescue_locked"] is None else int(x["rescue_locked"]["round"]) for x in (a, b)))
    return any(x < y for x, y in pairs) and not any(x > y for x, y in pairs)


def _statements(note):
    if note["stopped"] is not None:
        return ["stop"]
    if note["rescue_round"] is not None or note["rescue_locked"] is not None:
        return ["rescue", "rescue-seen"]
    return ["checkpoint", "seen", "turn"]


def after_start(stored, note, held=(), covered=None, accepted=None):
    """LDG-011: what a member may sign after a start. held has the roots of the histories that it holds with all entries, and covered is a covered checkpoint with all its entries.
    accepted is the note that it wrote or accepted last. When omitted in a case, take the note at the place if it is older than stored, and stored otherwise."""
    if note is None:
        return []
    if accepted is None:
        accepted = note if _older_note(note, stored) else stored
    if _older_note(note, accepted):
        return []  # the place lost notes, so this one counts as none
    if note == stored or note == accepted:
        return _statements(stored)  # after writing the stored note again
    number = lambda x, *names: [int(x[n]) for n in names]
    if covered and int(covered["term"]) > int(note["term"]):
        return ["checkpoint", "seen", "turn"]
    everything = _statements(note)
    if note["rescue_round"] is not None or note["rescue_locked"] is not None:
        return everything  # with the rounds of the note
    if note["stopped"]:
        return everything if note["stopped"]["root"] in held else []
    if covered and (number(covered, "term", "epoch") > number(note, "term", "promised") or number(covered, "term", "epoch") == number(note, "term", "promised") and int(covered["size"]) >= int(note["seen"]["size"])):
        return everything
    if note["confirmed"]["root"] not in held:
        return []
    return everything if note["seen"]["root"] in held else ["turn"]


def start_from_state(name, checkpoint, rows, last_entry, tiles, carried=None, recent=(), matters=()):
    """LDG-042: a book without the entries before a covered checkpoint. recent has the entries before it that the reader holds, in order, and at least those of the last 86,400 seconds, or of the last owed_for_seconds.
    matters has the entries of open matters, in order."""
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
    debts = {(r["account"][5:], r["asset_id"], r["exponent"]): int(r["delta"]) for r in rows if r["row"] == "balance" and r["account"].startswith("book:") and r["part"] == "free"}
    for entry in reversed(recent):  # back to the balances before this entry, which show the accounts that it opened
        for p in entry["postings"]:
            key = ("balance", *(p[m] for m in KEYS["balance"]))
            row = book.rows.pop(key, {"row": "balance", **p, "delta": "0"})
            if row["delta"] != p["delta"]:
                book.rows[key] = {**row, "delta": str(int(row["delta"]) - int(p["delta"]))}
        book.recent.insert(0, (entry["recorded_at"], book.who(entry), len(book.opens(entry)) if not _frees(entry) else None))
    book.debts = {key: [(None, int(book.get("balance", "book:" + key[0], "free", *key[1:]).get("delta", "0")), 0)] for key in debts}  # what was owed before the first of these entries has no known age
    for entry in recent:
        for p in entry["postings"]:
            key = (p["account"][5:], p["asset_id"], p["exponent"])
            if p["account"].startswith("book:") and p["part"] == "free":
                line, change = book.debts.setdefault(key, [(None, 0, 0)]), int(p["delta"])
                line.append((entry["recorded_at"], line[-1][1] + change, max(0, change)))
    for entry in matters:
        for item in entry["names"]:
            book.matters.setdefault(item["name"], []).append(entry)
    book.rows = {(r["row"], *(r[m] for m in KEYS[r["row"]])): r for r in rows}
    book.used = {r["name"] for r in rows if r["row"] == "name"} | {n["name"] for entry in (*recent, *matters, last_entry) for n in entry["names"]}
    book.whole = len(recent) == size
    _fit((checkpoint.get("extensions", {}).get("outside/1", []), book.outside()))
    return book


def rebuild(name, checkpoints, names, entries, carried=None):
    """LDG-026: what a reader reports. checkpoints are covered ones from several holders, names the digests in the lowest tiles of the newest one, and entries what was found."""
    if not checkpoints:
        raise Refused("EVIDENCE_MISSING", "no covered checkpoint")
    for point in checkpoints:
        _fit((point["book"], name))
    order = lambda c: (int(c["term"]), int(c["epoch"]), int(c["size"]), c["issued_at"])
    latest = max(map(order, checkpoints))
    _fit((len(names), latest[2]))
    history = root(names)
    matching = [c for c in checkpoints if order(c) == latest and c["root"] == history]
    if not matching:
        raise Refused("BINDING_MISMATCH", "the tiles do not match a newest checkpoint")
    newest = matching[0]
    found, book = {digest(e): e for e in entries}, Book(name, carried)
    missing = [str(i) for i, n in enumerate(names) if n not in found]
    if not missing:
        for n in names:
            book.enter(found[n])
            book.ended = False
        rebuilt = book.state()
        for point in matching:
            _fit((rebuilt, point["state"]))
    conflicts, longer = [], []
    for i, point in enumerate(checkpoints):
        size = int(point["size"])
        if size > len(names):
            longer.append(i)
        elif root(names[:size]) != point["root"]:
            conflicts.append(i)
    report = {"size": newest["size"], "issued_at": newest["issued_at"], "missing": missing, "conflicts": conflicts}
    if longer:
        report["longer"] = longer
    return report


def may_delete(rows, entries, position, keep_seconds, covered):
    """LDG-043: whether a holder may delete the signed records that this entry names. covered is issued_at of the newest covered checkpoint."""
    entry, needed = entries[position], set()
    old = lambda e: instant(covered) - instant(e["recorded_at"]) > _seconds(keep_seconds)
    for row in rows:
        if row["row"] == "name" and row["until"] is None:
            chain, at = [], row["position"]
            while at is not None:
                chain.append(entries[int(at)])
                at = next(n["last"] for n in chain[-1]["names"] if n["name"] == row["name"])
            waits = row["name"].startswith("outside:") and sum(int(p["delta"]) for e in chain for p in e["postings"] if p["account"] == "reversible") < 0
            ended = row["name"].startswith("outside:") or any(r["type"] == "wwap.payment-result" for e in chain for r in e["results"])
            if waits or not ended or not old(chain[0]):
                needed |= {e["position"] for e in chain}
        if row["row"] == "transit":
            needed |= {e["position"] for e in entries if e["kind"] in ("out", "pass") and (e["to"]["book"], e["to"]["sequence"]) == (row["book"], row["sequence"])}
    return entry["kind"] not in ("members", "turn") and entry["position"] not in needed and old(entry)


# LDG-063 and LDG-064: from one book to another
def check_ways(manifest):
    """LDG-063: what a writer states about its books. Returns {book: {"from", "to"}}."""
    if "book-ways/1" not in manifest.get("extensions", {}):
        return {}
    stated = manifest["extensions"]["book-ways/1"]
    if not core.fits(stated, "book-ways/1") or "book-ways/1" in manifest.get("critical_extensions", ()):
        raise Refused("MALFORMED", "book-ways/1")
    _sorted(stated, lambda x: x["book"])
    for item in stated:
        for side in ("from", "to"):
            _sorted(item[side], lambda x: (x["book"], x["asset_id"], x["exponent"]))
            _fit((item["book"] in {x["book"] for x in item[side]}, False))
    return {item["book"]: {"from": item["from"], "to": item["to"]} for item in stated}


MOST_WAYS = 1024  # items in one list of book-ways/1


def find_ways(stated, clearing, first, last, asset_id, exponent):
    """LDG-063: every via that leads from the first book to the last one, the shortest first. stated has what the writers of some books state,
    and clearing the books with a writer whose manifest names the profile wwap:book-clearing/1."""
    def others(book, side):
        return {x["book"] for x in stated.get(book, {}).get(side, ()) if (x["asset_id"], x["exponent"]) == (asset_id, exponent)}

    def pays(one, next_one):
        """The book that gives the limit knows it best. A full list can lack this one."""
        silent = next_one not in stated or len(stated[next_one]["from"]) == MOST_WAYS
        return one in others(next_one, "from") or silent and next_one in others(one, "to")
    after = lambda book: others(book, "to") | {x for x in stated if book in others(x, "from")}
    before = lambda book: others(book, "from") | {x for x in stated if book in others(x, "to")}
    start, end = after(first), before(last)
    found = [[]] + [[c] for c in start | end] + [[c, d] for c in start for d in end] + [[c, x, d] for c in start for d in end for x in after(c) & before(d)]
    ways = [via for via in found if set(via) <= set(clearing) and len({first, last, *via}) == len(via) + 2 and all(pays(*step) for step in zip([first, *via], [*via, last]))]
    return sorted(ways, key=lambda via: (len(via), via))


def amount_to_move(price, free, opens_with):
    """LDG-064: what the caller brings to the book of the quote. free is null when it has no account there."""
    missing = int(price) - int(free or 0)
    if missing <= 0:
        return "0"
    return str(max(missing, int(opens_with)) if free is None else missing)


# LDG-031 to LDG-037: with the other documents
def check_book_quote(quote, record, understood=()):
    """LDG-031: what a caller checks in a quote that is paid from a book. record is the present book record that it accepts. understood has the other critical extensions that the caller knows, such as order/1."""
    core.check_record(quote, "wwap.quote", (*core.EXTENSIONS, "book/1", *understood))
    if quote["rail"] not in core.NAMES["rails"]:
        raise Refused("UNSUPPORTED_CRITICAL", "unknown rail")
    _fit((quote["rail"], "clearing"), (quote["record_keeper"] in (quote["caller"], quote["issuer"]), False))
    paid_from = quote.get("extensions", {}).get("book/1")
    if paid_from is None or "book/1" not in quote.get("critical_extensions", ()) or not core.fits(paid_from, "book/1"):
        raise Refused("MALFORMED", "book/1")
    _fit((paid_from, {"book": record["book"] or digest(record), "term_record": digest(record), "fee": "0"}), (quote["record_keeper"] in record["writers"], True))


def check_purchase(request, quote, acceptance, record, at, assets):
    """LDG-031 and LDG-064, after verifying signatures and the current book head. No funds move here."""
    core.check_record(request, "wwap.request")
    check_book_quote(quote, record)
    core.check_quote(request, quote, at, assets)
    core.check_record(acceptance, "wwap.acceptance", (*core.EXTENSIONS, "book/1"))
    if "book/1" in acceptance.get("extensions", {}):
        raise Refused("MALFORMED", "the acceptance refers to the book through the quote")
    core.check_acceptance(quote, acceptance, at)


def _covered_results(certificate, proven):
    positions = set(proven["entries"])
    for item in certificate["entries"]:
        entry = item["entry"]
        if entry["position"] in positions:
            for result in entry["results"]:
                _result_type(result)
                yield digest(result), int(entry["position"])


def _position(quote, record, results):
    _fit((record.get("issuer"), quote["record_keeper"]))
    name = digest(record)
    if name not in results:
        raise Refused("BINDING_MISMATCH", "no covered entry contains this record")
    return str(results[name])


def proven_result(quote, record, certificate, proven):
    """LDG-032: proven is the return value of check_certificate for this certificate."""
    _fit((certificate["book"], quote["extensions"]["book/1"]["book"]))
    return _position(quote, record, _index_results([(certificate, proven)]))


def prove_reply(body, quote, accepted):
    """LDG-032: match each result to an entry, independently of the order of the certificates."""
    _fit((accepted, quote["extensions"]["book/1"]["book"]))
    papers = body.get("with", body.get("records", []))
    proofs = [r for r in papers if r.get("type") == "wwap.certificate" and r.get("book") == accepted]

    def of_book(r):
        if r is None or r.get("type") == "wwap.certificate":
            return False
        rule = _result_type(r)
        keeper_result = r["type"] == "wwap.operation" or rule["purpose"] == "record-payment"
        return "signatures" not in r or (keeper_result and r.get("issuer") == quote["record_keeper"])

    records = [r for r in [body.get("operation"), body.get("receipt"), *papers] if of_book(r)]
    if records and not proofs:
        raise Refused("EVIDENCE_MISSING", "a record of the book without its proof")
    results = _index_results((proof, check_certificate(check_form(proof, "wwap.certificate"), accepted)) for proof in proofs)
    return [_position(quote, record, results) for record in records]


def _index_results(checked):
    results = {}
    for proof, proven in checked:
        for name, position in _covered_results(proof, proven):
            results[name] = min(results.get(name, position), position)
    return results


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


def may_see(entry, asker, term, signers=(), books=(), next_term=None, consents=(), what="entry", not_accepted=(), working=()):
    """LDG-038. signers signed records of the entry. The asker is a writer or member in books.
    working and not_accepted name statements that cannot count as consent here."""
    book_name = term["book"] or digest(term)
    if what == "entry" and entry is not None and entry["book"] != book_name:
        return False
    group = {*term["writers"], *term["members"], *(term["standby"] or ()), *term["rules"]["readers"]}
    if next_term is not None:
        if (next_term.get("type") == "wwap.book" and next_term.get("book") == book_name and next_term.get("previous") == digest(term)
                and next_term.get("term") == str(int(term["term"]) + 1)):
            name = digest(next_term)
            blocked = set(not_accepted) | set(working)
            agreed = {c["issuer"] for c in counted(consents, blocked) if c.get("book_record") == name}
            if name not in blocked:
                agreed.add(next_term["issuer"])
            if len(set(term["members"]) & agreed) >= term["quorum"]:
                group |= {*next_term["writers"], *next_term["members"], *(next_term["standby"] or ())}
    if what in ("row", "node") or entry is None:
        return asker in group
    inside = {p["account"] for p in entry["postings"]} | {link["account"] for link in (entry["to"],) if link}
    return (entry["kind"] in ("limit", "turn", "members") or asker in group | {*signers, *inside}
            or any(link and link["book"] in books for link in (entry["from"], entry["to"])))


def newest_entries(entries, names):
    """LDG-037: the positions of the entries that a certificate shows for names of LDG-041: for each name the newest entry with it."""
    newest = {}
    for entry in entries:
        for item in entry["names"]:
            name = item["name"]
            newest[name] = max(int(entry["position"]), newest.get(name, -1))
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
