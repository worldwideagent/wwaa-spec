"""How the vectors of ledger.md are checked. GROUPS names the profiles that need each file, and STEPS explains the step words. A profile that includes another one needs the files of both.

Run as a program, it repeats what sections 16 and 17 of ledger.md report:

    python3 standard/tools/check_ledger.py scale              sizes, counts and calculated rates
    python3 standard/tools/check_ledger.py model              every order of messages in small books (or "model 1 5" for lines 1 and 5)
    python3 standard/tools/check_ledger.py payments           random payments between books with dishonest ones
    python3 standard/tools/check_ledger.py payments control   the same without the list open, to show that the test finds the fault
    python3 standard/tools/check_ledger.py waits              how long dishonest writers can hold back a record (or "waits control")
    python3 standard/tools/check_ledger.py votes              how long honest writers that ask at once disturb each other (or "votes control")
    python3 standard/tools/check_ledger.py returns            random money from outside that waits, is used, becomes final, is taken back or leaves
"""
import copy
import datetime
import heapq
import json
import os
import random
import sys
import time
from functools import lru_cache
from itertools import combinations

import wwap_core as core
import wwap_ledger as ledger
from wwap_core import canonical, digest, raw_digest


def _record(item, records):
    return records[item] if isinstance(item, str) else item


def _steps(function, steps):
    out = []
    for step in steps:
        try:
            out.append(function(step))
        except core.Refused as error:
            out.append({"error": error.code})
    return out


def forms(case, _):
    record = core.parse(canonical(case["record"]))
    ledger.check_form(record, case["expected_type"])
    return {"accepted": True}


def quorums(case, _):
    if "old_members" in case:
        return ledger.shown_after_rescue(case["members"], case["quorum"], case["old_members"])
    return ledger.tolerance(case["members"], case["quorum"], case.get("places"), case.get("standby"), case.get("standby_quorum"))


def _entries(book, steps, records):
    def enter(step):
        book.enter(ledger.check_form(_record(step["entry"], records), "wwap.entry"))
        rows = {"rows": sorted(book.rows.values(), key=canonical)} if step.get("also") == "rows" else {}
        return {"size": str(book.size), "root": book.root, "state": book.state(), **rows}
    return _steps(enter, steps)


def books(case, records):
    first = ledger.check_form(_record(case["steps"][0]["entry"], records), "wwap.entry")
    return _entries(ledger.Book(first["book"]), case["steps"], records)


def older_ledgers(case, records):
    record = ledger.check_form(_record(case["book_record"], records), "wwap.book")
    return _entries(ledger.Book(digest(record), record["carried"]), case["steps"], records)


def histories(case, _):
    if "count" in case:
        names, edge = [raw_digest(str(i).encode()) for i in range(case["count"])], [[]]
        for name in names:
            ledger.extend(edge, name)
        assert ledger.edge_root(edge) == ledger.root(names)
        return {"root": ledger.root(names)}
    tiles, size = [core.unb64(t) for t in case["tiles"]], int(case["size"])
    if "shorter" in case:
        return {"extends": ledger.beginning(size, case["root"], tiles, int(case["shorter"]["size"])) == case["shorter"]["root"]}
    return {"leaf": ledger.check_path(size, case["root"], int(case["position"]), tiles)}


def states(case, _):
    if "count" in case:
        return {"state": ledger.state([{"row": "name", "name": raw_digest(str(i).encode()), "position": str(i), "until": None} for i in range(case["count"])])}
    return {"row": ledger.check_state_path(case["state"], case["key"], [core.unb64(n) for n in case["nodes"]])}


def certificates(case, records):
    certificate = ledger.check_form(_record(case["certificate"], records), "wwap.certificate")
    known = _record(case["known"], records) if case["known"] else None
    if "trusted_term" in case:
        known = ledger.later_start(case["trusted_term"], known)
    if "identities" in case:  # the signatures are real
        return ledger.check_signed_certificate(certificate, case["accepted"], known, ledger.Keys(case["at"], *([_record(x, records) for x in case[m]] for m in ("identities", "delegations"))))
    return ledger.check_certificate(certificate, case["accepted"], known, case.get("not_accepted", ()), case.get("not_checked", ()), case.get("working", ()))


def members(case, records):
    """The groups members, competitions and rescues."""
    if "replies" in case:
        term = ledger.check_form(_record(case["book"], records), "wwap.book")
        book = term["book"] or digest(term)
        base = [_record(e, records) for e in case.get("base", ())]
        start = ledger.next_start(case["replies"], case["tried"], term, book, case.get("not_accepted", ()), base)
        if any("last_covered" in attempt for attempt in case["tried"]):
            return {"start": start, "last_covered": ledger.newest_covered(case["replies"], term, book)}
        return {"start": start}
    kind, who = (ledger.Standby, case["standby_member"]) if "standby_member" in case else (ledger.Member, case["member"])
    member = kind(who, ledger.check_form(_record(case["book"], records), "wwap.book"), [_record(e, records) for e in case.get("holds", ())], case.get("covered"),
                  forked=case.get("forked", ()), made=case.get("made", ()), not_accepted=case.get("not_accepted", ()), halted=_record(case["halted"], records) if "halted" in case else None)

    signed = {digest(r): r for r in records.values() if r["type"] not in ("wwap.book", "wwap.entry")}

    def papers(step):
        out = {digest(_record(item, records)): _record(item, records) for item in step["papers"]} if "papers" in step else dict(signed)
        if "next_book" in step:
            record = _record(step["next_book"], records)
            out = {**out, digest(record): record, "consents": step["consents"], "ready": step["ready"], "working": step.get("working", ())}
        return {**out, "certificates": step["certificates"]} if "certificates" in step else out

    def do(step):
        if step["do"] == "new-keys":
            member.keys += 1
            return {"keys": "new"}
        try:
            got = act(step)
        except core.Refused as error:
            got = {"error": error.code}
            if isinstance(error, ledger.Behind):
                got["sends"] = error.shown
            if isinstance(error, ledger.LaterRound):
                got["round"] = error.round
        if step.get("also") == "note":
            got["note"] = member.note()
        if member.keys and "statement" in got:  # after new keys the reply also says with which keys the member signed
            subject = digest(_record(step["turn" if step["do"] == "ask-turn" else "checkpoint"], records))
            got["keys"] = "present" if member.signed[got["statement"], subject] == member.keys else "earlier"
        return got

    def act(step):
        if step["do"] == "resign":
            return member.resign(step["statement"])
        entries = [_record(e, records) for e in step.get("entries", ())]
        not_accepted = (*case.get("not_accepted", ()), *step.get("not_accepted", ()))
        if step["do"] in ("ask-turn", "turned"):
            turn = ledger.check_form(_record(step["turn"], records), "wwap.turn")
            if step["do"] == "ask-turn":
                return {"statement": member.ask_turn(turn, step["at"], step["passed"], step["contradiction"], step["signed_by"], entries, papers(step), step["proof"], step.get("ended"), not_accepted)}
            member.turned(turn, step["cosigns"], entries, not_accepted, papers(step))
            return {"confirmed": str(member.confirmed)}
        if "book_record" in step:
            record, working = ledger.check_form(_record(step["book_record"], records), "wwap.book"), step.get("working", ())
            if step["do"] == "stop":
                return {"statement": member.ask_stop(record, step["from"], step["at"], step["person"], entries, papers(step), step.get("proof", ()), not_accepted)}
            if step["do"] == "rescued":
                return {"confirmed": member.rescued(record, step["consents"], step["proof"], entries, not_accepted, working)}
            if step["do"] == "propose":
                return {"statement": member.propose(record, int(step["round"]), step["proposer"], step["from"], step["at"], step["person"], step["stops"], step["consents"], step["ready"], entries, papers(step), step.get("seen", ()), not_accepted, working)}
            return {"statement": member.confirm(record, int(step["round"]), step["from"], step["at"], step["seen"], not_accepted)}
        checkpoint = ledger.check_form(_record(step["checkpoint"], records), "wwap.checkpoint")
        if step["do"] == "checkpoint":
            return {"statement": member.checkpoint(checkpoint, step["at"], entries, papers(step))}
        if step["do"] == "show":
            return {"statement": member.show(checkpoint, step["cosigns"], not_accepted, step.get("at"))}
        old = ledger.check_form(_record(step["old"], records), "wwap.book") if "old" in step else None
        member.cover(checkpoint, step["cosigns"], old, not_accepted)
        return {"confirmed": str(member.confirmed)}
    return _steps(do, case["steps"])


def pauses(case, _):
    if "date" in case:
        quoted = case.get("quoted_term")
        date = ledger.new_date(case["date"], case["entries"], case["term"], quoted)
        return {"date": date, "passes": (core.instant(date) + ledger.grace(case["term"], quoted)).strftime("%Y-%m-%dT%H:%M:%SZ")}
    ledger.check_since(case["entry"], case["last_covered"], case["pulse_seconds"])
    return {"accepted": True}


def restarts(case, _):
    if "wanted" in case:
        return ledger.replace_note(case["accepted"], case["place"], case["wanted"], case.get("answer", "known"), case.get("reached", True))
    return {"may_sign": ledger.after_start(case["stored"], case["note_elsewhere"], case["held"], case["covered"], case["accepted"] if "accepted" in case else None)}


def member_changes(case, records):
    ledger.check_change(_record(case["old"], records), case["new"], case["entry"], case["history"], case["consents"], case["ready"], case.get("not_accepted", ()), case.get("working", ()))
    return {"accepted": True}


def replacements(case, records):
    term = ledger.check_form(_record(case["term"], records), "wwap.book")
    if "due" in case:
        return {"may_be_replaced": ledger.replaces_now(term, case["due"])}
    more = {"forked": case.get("forked", False), "promoted": case.get("promoted")}
    if "new" in case:
        ledger.agrees_to_replace(term, ledger.check_form(case["new"], "wwap.book"), case["heard"], case["at"], case["asked"], case["answered"], **more)
        return {"agrees": True}
    return ledger.replacement(term, case["heard"], case["at"], case["ready"], **more)


def older_entries(case, _):
    return {"do": ledger.older_entry(case["certified"], case["present"], [core.unb64(t) for t in case["tiles"]], case.get("term"), case.get("not_accepted", ()))}


def conflicts(case, _):
    if "carried" in case:
        for part in case["carried"]:
            ledger.check_consents(ledger.check_form(part["record"], "wwap.book"), part["consents"])
        return {"keeper_at_fault": ledger.carried_twice(*case["carried"])}
    given = case["first"], case["second"], [core.unb64(t) for t in case["tiles"]]
    extra, start = (case.get("term"), case.get("not_accepted", ())), case.get("from")
    if "confirmed_term" not in case:  # two statements of a witness (LDG-053)
        return {"fault": ledger.is_conflict(*given)}
    return {"fault": ledger.is_conflict(*given, *extra, start), "stops": ledger.stops(*given, case["confirmed_term"], *extra, case.get("rescued_terms", ()), start, case.get("covered_in"))}


def comparisons(case, _):
    shown = [{"holder": str(i), **item} for i, item in enumerate(case["shown"])]
    return {"do": ledger.compare_heads(case["relied"], shown, case["waits"])}


def transfers(case, records, *, outside=False):
    """The groups rules, outside, transfers and clearing."""
    all_books = {name: ledger.Book(name) for name in case["books"]}

    def do(step):
        rules = _record(step.get("rules", case["rules"]), records)
        book, entry = all_books[step["book"]], ledger.check_form(_record(step["entry"], records), "wwap.entry")
        ledger.check_papers(book, entry, {digest(r): r for r in (_record(x, records) for x in step["shown"])}, rules, step.get("doubt", False), [digest(_record(x, records)) for x in step.get("unproven", ())], case.get("writers", ()))
        ledger.check_rules(book, entry, rules)
        book.enter(entry)
        result = {"rows": sorted((r for r in book.rows.values() if r["row"] != "name"), key=canonical)}
        if outside or step.get("also") == "outside":
            result["outside"] = book.outside()
        return result
    return _steps(do, case["steps"])


def outside(case, records):
    return transfers(case, records, outside=True)


def starts(case, _):
    if "keep_seconds" in case:
        book, entries = ledger.Book(case["entries"][0]["book"]), case["entries"]
        for entry in entries:
            book.enter(entry)
        return {"may_delete": [e["position"] for i, e in enumerate(entries) if e["records"] and ledger.may_delete(book.rows.values(), entries, i, case["keep_seconds"], case["covered"])]}
    book = ledger.start_from_state(case["checkpoint"]["book"], case["checkpoint"], case["rows"], case["last_entry"], case["tiles"], case.get("carried"), case.get("recent", ()), case.get("matters", ()))
    if "papers" in case:
        ledger.check_papers(book, case["next"], {digest(r): r for r in case["papers"]}, case["rules"])
    if "rules" in case:
        ledger.check_rules(book, case["next"], case["rules"])
    book.enter(case["next"])
    return {"size": str(book.size), "root": book.root, "state": book.state()}


def rebuilds(case, _):
    return ledger.rebuild(case["checkpoints"][0]["book"], case["checkpoints"], case["names"], case["entries"])


def key_limits(case, _):
    if "record_type" in case:
        return {"counts": ledger.authority_counts(case["record_type"], case["by_core"], case["position"], case["ended"])}
    return ledger.book_limit(case["limits"], case["writers"], case["asset_id"], case["exponent"])


def quotes(case, records):
    if "request" in case:
        ledger.check_purchase(case["request"], case["quote"], case["acceptance"], records[case["book_record"]], case["at"], case["assets"])
        return {"accepted": True}
    if "order" in case:
        return {"fee": ledger.check_order(case["order"], case["book"], case["writers"])}
    if "body" in case:
        assert core.fits(case["body"], "body.submit-reply" if "records" in case["body"] else "body.accept-reply")
        return {"positions": ledger.prove_reply(case["body"], case["quote"], case["quote"]["extensions"]["book/1"]["book"])}
    if "certificate" in case:
        proven = ledger.check_certificate(case["certificate"], case["certificate"]["book"])
        return {"position": ledger.proven_result(case["quote"], case["record"], case["certificate"], proven)}
    ledger.check_book_quote(case["quote"], records[case["book_record"]], case.get("understood", ()))
    return {"accepted": True}


def book_ways(case, _):
    if "price" in case:
        return {"amount": ledger.amount_to_move(case["price"], case["free"], case["opens_with"])}
    if "stated" in case:
        return {"ways": ledger.find_ways(case["stated"], case["clearing"], case["first"], case["last"], case["asset_id"], case["exponent"])}
    ledger.check_ways({"extensions": {"book-ways/1": case["value"]}, "critical_extensions": case["critical_extensions"]})
    return {"accepted": True}


def lists(case, records):
    return {"kept": ledger.to_list(case["listed"], {term: records[name] for term, name in case["terms"].items()}, case["faults"], case["proofs"], case["extended"])}


def reads(case, records):
    if "body" in case:
        if not core.fits(case["body"], "body.book-read" + ("-reply" if case["reply"] else "")):
            raise core.Refused("MALFORMED")
        return {"body": "success"}
    if "newest" in case:
        return {"positions": [str(p) for p in ledger.newest_entries(case["entries"], case["newest"])]}
    if "asked" in case:
        ledger.answers(case["asked"], case["writer"])
        return {"answers": True}
    if "asker" in case:
        term = ledger.check_form(_record(case.get("term", "first"), records), "wwap.book")
        next_term = ledger.check_form(_record(case["next_term"], records), "wwap.book") if case.get("next_term") else None
        return {"given": ledger.may_see(case.get("entry"), case["asker"], term, case.get("signers", ()), case.get("books", ()),
                                        next_term, case.get("consents", ()), case.get("what", "entry"), case.get("not_accepted", ()), case.get("working", ()))}
    return {"found": ledger.check_read_reply(case["names"], case["objects"])}


READER, CALLER, MEMBER, STANDBY, WRITER = ["wwap:book-reader/1"], ["wwap:book-caller/1"], ["wwap:book-member/1"], ["wwap:book-standby/1"], ["wwap:book-writer/1"]
GROUPS = {
    "forms": (forms, READER), "quorums": (quorums, READER), "books": (books, READER), "histories": (histories, READER), "states": (states, READER), "certificates": (certificates, READER),
    "older-entries": (older_entries, READER), "conflicts": (conflicts, READER), "rules": (transfers, READER), "outside": (outside, READER), "older-ledgers": (older_ledgers, READER), "starts": (starts, READER), "rebuilds": (rebuilds, READER), "reads": (reads, READER), "lists": (lists, READER), "pauses": (pauses, READER),
    "members": (members, MEMBER), "competitions": (members, MEMBER), "rescues": (members, MEMBER + STANDBY), "restarts": (restarts, MEMBER + STANDBY), "member-changes": (member_changes, MEMBER), "replacements": (replacements, MEMBER),
    "key-limits": (key_limits, WRITER), "quotes": (quotes, CALLER + WRITER), "ways": (book_ways, CALLER + WRITER),
    "transfers": (transfers, ["wwap:book-transfer/1"]), "comparisons": (comparisons, ["wwap:book-transfer/1"]), "clearing": (transfers, ["wwap:book-clearing/1"]),
}
STEPS = {
    "enter": "The book enters this entry, or refuses it and stays as it was",
    "enter-at": "The same in one of several books, with the records that this book holds for the entry in shown. doubt says that the member has a reason of its own to refuse a payment, and unproven names records whose signature does not verify",
    "checkpoint": "A checkpoint arrives at the member, with the entries that it may not have yet. papers names the signed records that came with this copy, if not all are there",
    "show": "The writer shows the member the statements about a checkpoint",
    "cover": "A checkpoint arrives with the statements that cover it",
    "ask-turn": "A possible writer asks the member for the statement turn",
    "turned": "A turn arrives with the statements that make it valid",
    "stop": "A rescued book record that continues from this history is proposed to an old member. person says whether a person there confirmed exactly this record.",
    "propose": "The proposer of a round asks a standby member for the statement rescue-seen. person as before, and seen has statements rescue-seen from an earlier round",
    "confirm": "The proposer shows the statements rescue-seen of a round and asks for the statement rescue",
    "rescued": "The book record of a valid rescue arrives with its consents and its proof",
    "resign": "Someone sends a statement checkpoint back to the member to sign again with identity keys alone",
    "new-keys": "The member changes its keys (WIR-019). From here on expect also says whether the statement in the reply is signed with its present keys",
}


# Sections 16 and 17 of ledger.md
def scale():
    """Sizes with real lengths of signatures, and counts. Nothing here depends on the speed of the computer."""
    with open(os.path.join(core.HERE, "vectors", "ledger", "certificates.json"), encoding="utf-8") as file:
        certificate = next(c for c in json.load(file)["cases"] if c["id"] == "term-known")["certificate"]
    with open(os.path.join(core.HERE, "vectors", "ledger", "transfers.json"), encoding="utf-8") as file:
        records = json.load(file)["records"]
    suite = "slh-dsa-shake-128s"
    real = {"suite": suite, "key_id": "k" + "0" * 32, "value": core.b64(bytes(core.SUITES[suite]["signature"]))}

    def signed(value):
        if isinstance(value, list):
            return [signed(v) for v in value]
        return {k: [real] if k == "signatures" else signed(v) for k, v in value.items()} if isinstance(value, dict) else value
    size = lambda value: len(canonical(signed(value)))
    checkpoint, one = certificate["head"]["checkpoint"], copy.deepcopy(certificate)
    print("signature suite", suite)
    print("checkpoint with 3 statements:", size(certificate["head"]), "bytes")
    for count in (10 ** 6, 10 ** 9):
        levels, rows = 0, count
        while rows > 1 or not levels:
            levels, rows = levels + 1, (rows + 15) // 16
        one["entries"] = [{"entry": certificate["entries"][1]["entry"], "tiles": [core.b64(bytes(1024))] * levels}]
        print(f"proof of one entry of {count} for a reader that knows the term: {levels} tiles, {size(one)} bytes")
    entry, order = size(records["o1"]), size(records["t1"])
    print(f"entry of kind out {entry} bytes, its transfer {order} bytes, 256 of both {256 * (entry + order) + size(checkpoint)} bytes of 4194304 allowed")
    print(f"one round with 4 members: 1 checkpoint, 4 seen, 4 checkpoint = 9 signatures. With 13 members: {1 + 2 * 13}")
    source = random.Random(1)
    for count in (10 ** 3, 10 ** 5, 10 ** 6):
        keys, depths = sorted(source.getrandbits(64) for _ in range(count)), []
        for _ in range(200):
            key, depth, low, high = source.getrandbits(64), 0, 0, count
            while high - low > 16:
                depth += 1
                low, high = (_first(keys, key >> 64 - 4 * depth << 64 - 4 * depth), _first(keys, (key >> 64 - 4 * depth) + 1 << 64 - 4 * depth))
            depths.append(depth + 1)
        print(f"state with {count} rows: a change of one row computes {min(depths)} to {max(depths)} nodes again, at most {1025 * (max(depths) - 1) + 2049} bytes")
    print("names of 100000 accounts with 10 payments a day, each kept 31 days:", 100000 * 10 * 31, "rows. Names of payments outside in 10 years, 2 a month:", 100000 * 2 * 12 * 10, "rows")
    rates(size(records["o1"]), size(records["t1"]), size(certificate["head"]))


def rates(entry, order, head, signing=0.43, checking=0.00043, travel=0.2):
    """Calculated. The seconds for making and checking one slh-dsa-shake-128s signature were measured on a laptop. The book has 7 members, quorum 5 and 100000 accounts that make 10 payments a day.
    A round is three signatures one after the other and two round trips. At the peak there are 5 times as many payments, and every fifth goes to another book."""
    second, round_time, head = 100000 * 10 / 86400, 3 * signing + 2 * travel, head * 6 // 4
    for gather in (1, 10, 60):
        between = min(max(round_time, gather), 256 / second)
        print(f"gather_seconds {gather}: an entry is covered after at most {between + round_time:.1f} s, {86400 / between * 15:.0f} signatures a day")
    for text, count, shared in (("each payment has its own certificate", 4194304 // (2 * entry + order + 8 * 1366 + head), 1), ("23 payments share one", 4194304 // (2 * entry + order + 8 * 1366 + head // 23), 23), ("the certificates come before the checkpoint", 256, 23)):
        rate = count / (round_time + count * (1 + 6 / shared) * checking)
        print(f"a clearing book, when {text}: {count} payments in a message, {rate:.0f} a second, the peak of {rate / (second * 5 * 0.2):.0f} such books")


def _first(keys, value):
    low, high = 0, len(keys)
    while low < high:
        middle = (low + high) // 2
        low, high = (middle + 1, high) if keys[middle] < value else (low, middle)
    return low


SWAP = str.maketrans("ab", "ba")


def explore(members=4, quorum=3, two_steps=True, start_rule=True, proof=True, backups=0, note=2, kept=True, false_entry=False, private=None, dishonest=1, successor=None, histories=("", "a", "b"), epochs=2, most=None, late=False):
    """Visit every reachable state of a small book: one dishonest member and dishonest writers in two epochs, who show anything to anybody in any order.

    A history is "", "a" or "b". The two entries exclude each other, such as a payment and a change of members at one position. An honest member is a tuple: the highest epoch that it promised, its present epoch,
    the history that it confirmed, the longest one that it has seen, its statements seen, checkpoint and turn, each as a number with one bit for an epoch and a history, and 1 after a start from an empty backup.
    note says how many histories its note has, and kept whether it also repeats the statements that it was shown. With false_entry, no honest member accepts entry b in a checkpoint, because its instant is wrong.
    With private, one honest member refuses entry a in a checkpoint for what only it knows, and with "start" also in the start of a turn.
    With successor, a new writer has only what the messages give it: "letter" is the text, "claims" the longest history that has a proof under LDG-016, and "repair" the longest of the highest epoch that a quorum proves.
    A state then counts when the dishonest members, silent or with old histories, can keep this writer from a turn for ever. It knows only the beginning, or what one honest member knows.
    Returns the first fault, the number of states, and with how many of the states in which all backups were used no start is left that every honest member accepts, when the dishonest one says nothing more."""
    histories, others, enough = list(histories), quorum - dishonest, 2 * quorum - members
    count = len(histories)
    extends = [[x.startswith(y) for y in histories] for x in histories]
    swap = [histories.index(h.translate(SWAP)) for h in histories]
    bit = lambda epoch, x: 1 << epoch * count + x
    pairs = [[(i // count, i % count) for i in range(epochs * count) if mask >> i & 1] for mask in range(1 << epochs * count)]
    flipped = [sum(bit(e, swap[x]) for e, x in found) for found in pairs]
    about = [sum(1 << x for x in {x for _, x in found}) for found in pairs]
    holds = [sum(1 << y for y in range(count) if any(extends[x][y] for _, x in found)) | 1 for found in pairs]

    @lru_cache(None)
    def swapped(member):
        promised, epoch, x, s, seen, given, votes, *more = member
        return (promised, epoch, swap[x], swap[s], flipped[seen], flipped[given], flipped[votes], *more)

    def one_of_equals(group):
        """States that differ only in the names of members or entries count once."""
        same = tuple(sorted(group))
        return same if false_entry or private else min(same, tuple(sorted(map(swapped, group))))

    def with_quorum(masks):
        found = 0
        for some in combinations(masks, others):
            common = -1
            for mask in some:
                common &= mask
            found |= common
        return found

    @lru_cache(None)
    def steps(member, covered, turns, seen_by_others, shown, may_restart):
        """What this member can become next. The masks say what a quorum and what enough others for a proof have stated."""
        promised, epoch, x, s, seen, given, votes, restarted, knows = member
        doubts = lambda y: knows and histories[y] == "a" and x != y
        out = [(max(promised, e), e, y, y, seen, given, votes, restarted) for e, y in pairs[turns] if e > epoch]
        out += [(promised, epoch, y, y, seen, given, votes, restarted) for e, y in pairs[covered] if e == epoch and extends[y][x] and extends[y][s]]
        for y in range(1, count) if promised == epoch else ():
            if two_steps and extends[y][x] and extends[y][s] and not (false_entry and histories[y] == "b") and not doubts(y):
                out.append((promised, epoch, x, y, seen | bit(epoch, y), given, votes, restarted))
            if extends[y][x] and (not two_steps or seen & seen_by_others & bit(epoch, y)):
                out.append((promised, epoch, y, s if two_steps else y, seen, given | bit(epoch, y), votes, restarted))
        for y in range(count):
            if (extends[y][x] or not start_rule) and (y == x or not proof or shown >> y & 1) and not (private == "start" and doubts(y)):
                out += [(e, epoch, x, s, seen, given, votes | bit(e, y), restarted) for e in range(promised + 1, epochs)]
        if late:  # LDG-021 as repaired: whoever knows that a checkpoint is covered can still give its statement for it, whatever its epoch
            out += [(promised, epoch, x, s, seen, given | bit(e, y), votes, restarted) for e, y in pairs[covered]]
        if may_restart and not restarted:
            begin = dict(pairs[turns]).get(epoch, 0)
            out.append((0, 0, 0, 0, seen, given, votes, 1) if not note else (promised, epoch, x if note == 2 else begin, s, seen, given, votes, 1))
            out += [(promised, e, y, y, seen, given, votes, 1) for e, y in pairs[covered] if note and e == promised and len(histories[y]) >= len(histories[s])]
        return [(*new, knows) for new in out]

    def can_follow(group, turns):
        """Whether a start is left that every honest member accepts, when the dishonest one says nothing more. A restarted member has lost its entries and what others had stated."""
        whole, held = [m for m in group if not m[7]], 1
        for m in whole:
            held |= holds[m[4] | m[5] | m[6]]
        epoch, begin = max([(e, x) for e, x in pairs[turns] if any(m[1] == e for m in whole) or all(m[6] & bit(e, x) for m in group)], default=(0, 0))
        confirmed = [begin if m[1] < epoch else m[2] for m in group]
        for x in range(count):
            if held >> x & 1 and all(extends[x][y] for y in confirmed) and all(held >> m[2] & 1 for m in group if m[7] and m[1] >= epoch) and not (private == "start" and histories[x] == "a" and any(m[8] and y != x for m, y in zip(group, confirmed))):
                say = sum(y == x or not m[7] and about[m[4] | m[6]] >> x & 1 for m, y in zip(group, confirmed))
                if not proof or all(y == x for y in confirmed) or say >= enough or kept and any(about[m[5]] >> x & 1 for m in whole):
                    return True
        return False

    def kept_out(group, covered, turns, seen_by_others):
        """Whether the new writer can be kept from a turn for ever, in one of its roles."""
        stated = [about[m[4] | m[5] | m[6]] for m in group]
        count_of = lambda x: sum(mask >> x & 1 for mask in stated)
        valid = dict(pairs[turns])
        rank = lambda found: (found[0], len(histories[found[1]])) if successor == "repair" else len(histories[found[1]])
        proven = pairs[seen_by_others] + pairs[turns] + pairs[covered]  # what a quorum proves
        if successor == "claims":  # with what the dishonest ones add, 2q - n statements
            proven = proven + [(0, x) for x in range(count) if count_of(x) >= enough - dishonest]

        def refuse(start, shown):
            """The honest members that refuse this start, each with the epoch and the history that it confirmed. shown is the epoch whose valid turn the writer shows."""
            out = []
            for m in group:
                epoch, x = (shown, valid[shown]) if shown > m[1] and shown in valid else (m[1], m[2])
                if not extends[start][x] or start != x and count_of(start) < enough:
                    out.append((epoch, x))
            return out
        for me in [None] + list(set(group)):
            begin = (me[1], me[2]) if me else (0, 0)
            if successor == "letter":
                if all(refuse(x, begin[0]) for x in {begin[1], me[3] if me else 0, *(x for _, x in pairs[covered])}):  # it may read every covered head
                    return True
                continue
            line, visited = [begin], {begin}
            while line:
                now = line.pop()
                replies = refuse(now[1], now[0])
                if not replies:
                    continue
                for offer in [now] + proven:
                    # the repair keeps the best that is proven. A builder that goes by the length alone takes the longest of the newest replies, also when this is the one that just failed. When two are equally long, it takes the honest one
                    following = max([now] + replies + [offer] if successor == "repair" else replies + [offer], key=rank)
                    if following == now:
                        return True
                    if following not in visited:
                        visited.add(following)
                        line.append(following)
        return False
    first = one_of_equals(((0,) * 9,) * (members - dishonest - 1) + ((0,) * 8 + (int(bool(private)),),))
    known, stack, stuck, total = {first}, [first], 0, 0
    while stack:
        group = stack.pop()
        covered, turns, seen_by_others = (with_quorum([m[i] for m in group]) for i in (5, 6, 4))
        for epoch, x in pairs[covered]:
            if any(not (extends[x][y] or extends[y][x]) for _, y in pairs[covered]):
                return "two contradictory histories are covered", len(known), stuck, total
            if any(later > epoch and not extends[begin][x] for later, begin in pairs[turns]):
                return "a covered entry is missing after a turn", len(known), stuck, total
        if false_entry and any(histories[begin] == "b" for _, begin in pairs[turns]):
            return "a turn begins with an entry that no honest member accepted", len(known), stuck, total
        used = sum(m[7] for m in group)
        if used == backups:
            total, stuck = total + 1, stuck + (kept_out(group, covered, turns, seen_by_others) if successor else not can_follow(group, turns))
        stated = [about[m[4] | m[5] | m[6]] for m in group]
        shown = sum(1 << x for x in range(count) if not x or sum(mask >> x & 1 for mask in stated) >= enough - dishonest)
        if most and len(known) > most:
            return "stopped", len(known), stuck, total
        for i, member in enumerate(group):
            for new in steps(member, covered, turns, seen_by_others, shown, used < backups):
                following = one_of_equals(group[:i] + (new,) + group[i + 1:])
                if following not in known:
                    known.add(following)
                    stack.append(following)
    return "no fault", len(known), stuck, total


def model(*lines):
    for number, (text, change) in enumerate((
            ("as written, 4 members with quorum 3", {}), ("one member starts from an empty backup", dict(backups=1)), ("one does, and members repeat only their own statements", dict(backups=1, kept=False)), ("all three honest members do", dict(backups=3)),
            ("one of them does, and the note has one history", dict(backups=1, note=1)), ("one of them does, and there is no note", dict(backups=1, note=0)),
            ("one honest member refuses an entry for what only it knows", dict(private="checkpoint")), ("the same, also in the start of a turn", dict(private="start")),
            ("without the statement seen", dict(two_steps=False, proof=False)), ("as written, and one entry has a wrong instant", dict(false_entry=True)), ("the same without the proof for a start", dict(false_entry=True, proof=False)),
            ("the start can leave out what a member confirmed", dict(start_rule=False)), ("as written, and a member gives its statement for a covered checkpoint at any time", dict(late=True)), ("quorum 2 of 4", dict(quorum=2)), ("quorum 2 of 3", dict(members=3, quorum=2))), 1):
        if lines and str(number) not in lines:
            continue
        begun = time.time()
        fault, count, stuck, last = explore(**change)
        print(f"{number}. {text}: {fault}, {count} states" + (f", no start is left in {stuck} of {last}" if fault == "no fault" else "") + f", {time.time() - begun:.0f} s", flush=True)


def payments(control=None, runs=24, steps=150):
    """Random payments from 2 books over 1 to 3 clearing books in a row to 2 others, all with the reference. One sending entry of ten arrives 35 days late or never, and a book refuses one payment of ten because a comparison under LDG-046 failed.
    In turn all books are honest, or the first payer sends money that nobody has, or one clearing book pays with money that nobody paid in, or one book disappears for good. With "control", entries of kind taken ignore the list open."""
    unit, limit, paid_in, missing_for = {"asset_id": "test:credit", "exponent": 2}, 500, 300, 30 * 24
    when = lambda hour: (datetime.datetime(2027, 3, 1) + datetime.timedelta(hours=hour)).strftime("%Y-%m-%dT%H:%M:%SZ")
    done = dict.fromkeys(("accepted", "refused", "returned", "closed", "wrong", "late", "claim", "claims", "passed on"), 0)
    for run in range(runs):
        source, fault, hour = random.Random(run), ("none", "payer", "clearing", "gone")[run // 3 % 4], 0
        middle, ends = ["c%d" % i for i in range(run % 3 + 1)], ["r0", "r1"]
        bad = {"payer": "p0", "clearing": source.choice(middle), "gone": source.choice(middle + ends)}.get(fault)
        follows = {"p0": middle[:1], "p1": middle[:1], **{x: middle[i + 1:i + 2] or ends for i, x in enumerate(middle)}, "r0": [], "r1": []}
        ways, name = [(x, y) for x in follows for y in follows[x]], {x: raw_digest(("payments " + x).encode()) for x in [*follows, "person", "payee", "witness"]}
        books, lines, papers, sent, limits = {x: ledger.Book(name[x]) for x in follows}, {x: [] for x in follows}, {}, {way: [] for way in ways}, {}
        counters = lambda x, y: books[x].get("book", name[y])

        def enter(x, kind, postings=(), **k):
            entry = {"type": "wwap.entry", "version": 1, "book": name[x], "position": str(books[x].size), "kind": kind, "records": [], "names": [], "spent": [], "by": None, "from": None, "to": None, "limits": [], "results": [],
                     "since": None, "nonce": "n", "recorded_at": when(hour), "postings": [{"account": a, "part": p, **unit, "delta": str(d)} for a, p, d in sorted(postings)], **k}
            if not control or kind != "taken":
                ledger.check_papers(books[x], entry, papers, rules, doubt=True)
            books[x].enter(entry)
            lines[x].append(entry)
            papers[digest(entry)] = entry
            return digest(entry)

        rules = {"witnesses": [{"account": x, "identity": name["witness"]} for x in follows], "witnesses_needed": 1, "prices": [], "owed_for_seconds": 34560000}

        def invent(x, account):
            books[x].rows[("balance", account, "free", *unit.values())] = {"row": "balance", "account": account, "part": "free", **unit, "delta": "1000"}

        def send(x, y, record, kind, payer, **k):
            amount, first = int(record["amount"]["amount"]), kind == "out"
            names = [{"name": ledger.name_of([record["type"], record["issuer"], record["transfer_id"]]), "last": None, "until": record["expires_at"]}] if first else []
            to = {"book": name[y], "sequence": counters(x, y).get("sent", "0"), "account": record["issuer"], "entry": None, "open": None}
            entry = enter(x, kind, [(payer, "free", -amount), ("book:" + name[y], "held", amount)], records=sorted([digest(record), limits[y, x]]), names=names, by=record["issuer"] if first else None, to=to, **k)
            sent[x, y].append((entry, record, hour, hour + source.choice([0] * 18 + [35 * 24, 10 ** 9])))

        def decide(x, y):
            """The first payment of x that has arrived at y and can be decided. Returns whether there was one."""
            still = counters(y, x).get("open", ["0"])
            for number, (entry, record, begun, arrives) in enumerate(sent[x, y]):
                if arrives > hour or str(number) not in still and number < int(still[-1]):
                    continue
                skips, refused, amount = number > int(still[-1]), int(counters(y, x).get("refused", "0")), int(record["amount"]["amount"])
                came = {"book": name[x], "sequence": str(number), "entry": entry, "open": ledger.still_open(still, str(number)), "refused": str(refused)}
                if fault == "clearing" and y == bad:
                    invent(y, "book:" + name[x])
                for kind in ("refused",) if source.random() < 0.1 else ("accepted", "refused"):
                    try:
                        if kind == "refused":
                            enter(y, kind, records=[digest(record)], **{"from": {**came, "refused": str(refused + 1)}})
                        elif follows[y]:
                            send(y, next(z for z in follows[y] if name[z] in (*record["via"], record["to_book"])), record, "pass", "book:" + name[x], **{"from": came})
                        else:
                            enter(y, "in", [(name["payee"], "free", amount), ("book:" + name[x], "free", -amount)], records=[digest(record)], **{"from": came})
                    except core.Refused as error:
                        if error.code == "BINDING_MISMATCH":
                            assert skips and hour - begun <= missing_for, "a payment that can be decided was not"
                            return False
                        assert error.code == "FUNDS_NOT_AVAILABLE", error
                        continue
                    assert not skips or hour - begun > missing_for, "a missing payment was passed over too early"
                    done[kind], done["late"] = done[kind] + 1, done["late"] + skips
                    return True
            return False

        def close(x, y):
            """Return the next refused payment to its owner, or else close what was accepted. Returns whether there was something to do."""
            decisions, returned = [e for e in lines[y] if e["from"] and e["from"]["book"] == name[x]], int(counters(x, y).get("returned", "0"))
            transit, refusals = {key[2]: row for key, row in books[x].rows.items() if key[:2] == ("transit", name[y])}, [e for e in decisions if e["kind"] == "refused"]
            if len(refusals) > returned:
                number, entry = refusals[returned]["from"]["sequence"], digest(refusals[returned])
                if control and number not in transit:
                    return False
                amount, account = int(transit[number]["amount"]), transit[number]["account"]
                enter(x, "back", [("book:" + name[y], "held", -amount), (account, "free", amount)], to={"book": name[y], "sequence": number, "account": account, "entry": entry, "open": None})
                done["returned"] += 1
                return True
            still = decisions[-1]["from"]["open"] if decisions else ["0"]
            still = still[-1:] if control else still
            over = [number for number in transit if number not in still and int(number) < int(still[-1])]
            if over:
                amount, kinds = sum(int(transit[number]["amount"]) for number in over), {e["from"]["sequence"]: e["kind"] for e in decisions}
                enter(x, "taken", [("book:" + name[y], "held", -amount), ("book:" + name[y], "free", amount)], to={"book": name[y], "sequence": decisions[-1]["from"]["sequence"], "account": None, "entry": digest(decisions[-1]), "open": still})
                done["closed"], done["wrong"] = done["closed"] + len(over), done["wrong"] + sum(kinds.get(number) not in ("in", "pass") for number in over)
            return bool(over)
        theirs = {}
        for x in books:
            before = [p for p, q in ways if q == x]
            for account, amount in [(name["person"], 1000)] if x in ("p0", "p1") else [("book:" + name[p], paid_in) for p in before] if x == "c0" else []:
                record = {"type": "wwap.paid-in", "version": 1, "issuer": name["witness"], "book": name[x], "name": "outside:" + x + "/" + account[-9:], "account": account, "amount": {**unit, "amount": str(amount)}, "rule": "invented", "reversible_until": when(0), "issued_at": when(0), "signatures": []}
                papers[digest(record)] = record
                theirs[account] = enter(x, "post", [(account, "free", amount), ("own", "free", -amount)], records=[digest(record)], names=[{"name": record["name"], "last": None, "until": None}])
            if before:
                entry = enter(x, "limit", limits=sorted(({"book": name[p], **unit, "amount": "0" if x == "c0" else str(limit)} for p in before), key=lambda item: item["book"]))
                limits.update({(x, p): entry for p in before})
        for x in ("p0", "p1"):  # LDG-050: who pays in gives the clearing book a limit first, and enters what it paid
            enter(x, "limit", limits=[{"book": name["c0"], **unit, "amount": str(paid_in)}])
            certified = theirs["book:" + name[x]]
            enter(x, "post", [("book:" + name["c0"], "free", -paid_in), ("own", "free", paid_in)], records=[certified], names=[{"name": certified, "last": None, "until": None}])
        for step in range(steps):
            hour, x = hour + source.randint(0, 6), source.choice(("p0", "p1"))
            alive = [way for way in ways if fault != "gone" or step <= steps // 2 or bad not in way]
            if source.random() < 0.4:
                record = {"type": "wwap.transfer", "version": 1, "transfer_id": "t%d" % step, "issuer": name["person"], "book": name[x], "via": [name[c] for c in middle], "to_book": name[source.choice(ends)], "to_account": name["payee"],
                          "amount": {**unit, "amount": str(source.randint(1, 60))}, "for": None, "fee": "0", "issued_at": when(hour), "expires_at": when(hour + 24), "signatures": []}
                papers[digest(record)] = record
                if fault == "payer" and x == bad:
                    invent(x, name["person"])
                try:
                    send(x, "c0", record, "out", name["person"])
                except core.Refused as error:
                    assert error.code == "FUNDS_NOT_AVAILABLE", error
            elif alive:
                source.choice((decide, decide, close))(*source.choice(alive))
        for hour in [hour + 36 * 24 * i for i in range(1, 5)]:  # everything late has come, and each book goes on until nothing is left to do
            while any([act(*way) for act in (decide, close) for way in alive]):
                pass
        for x, book in books.items():
            assert fault != "gone" and x == bad or not sum(int(r["delta"]) for r in book.rows.values() if r["row"] == "balance"), "money appeared or disappeared"
        arrived = [e["records"][0] for y in ends for e in lines[y] if e["kind"] == "in"]
        assert len(arrived) == len(set(arrived)), "a payment arrived twice"
        free, claims = lambda x, y: int(books[x].rows.get(("balance", "book:" + name[y], "free", *unit.values()), {"delta": "0"})["delta"]), []
        for x, y in () if control else alive:
            still = counters(y, x).get("open", ["0"])
            assert all(key[2] in still or int(key[2]) > int(still[-1]) for key in books[x].rows if key[:2] == ("transit", name[y])), "a decided payment is still in transit"
            if fault != "clearing" or y != bad:
                assert free(x, y) + free(y, x) == 0, "the two sides do not agree"
                assert -free(y, x) <= (0 if y == "c0" else limit), "more than the limit"
                claims += [-free(y, x)] * (y in ends)
                done["claim"], done["passed on"] = max(done["claim"], -free(y, x)), max(done["passed on"], free(x, y) + paid_in if y == "c0" else 0)
        done["claims"] = max(done["claims"], sum(claims))
    print(f"{runs} runs with {steps} steps: {done['accepted']} payments accepted, {done['refused']} refused, {done['returned']} returned, {done['closed']} closed, {done['wrong']} of these wrongly. {done['late']} were decided while an earlier one was missing")
    if not control:
        print(f"most that a book had to claim from the one before it: {done['claim']} with a limit of {limit}, two books behind one clearing book together {done['claims']}. Most that an honest first clearing book passed on for one book: {done['passed on']} with {paid_in} paid in")


def waits(control=None, runs=8):
    """How long dishonest writers can hold back one record. As many writers as may fail are dishonest and stand first in the list, all of them members, and one honest writer comes last. A record reaches every honest member at second 0, and each
    passes it to the present writer and to every later one. The dishonest writers send planned turns to themselves or each other, take over just before the honest one can or at random instants, and date everything 300 seconds ahead where the members let them.
    In two of three runs they also ask for a turn and never show the quorum, so that the honest writer gives way for nothing: once until a turn is valid, for a quarter of silent_seconds (LDG-016). Then the next one takes over just before this time ends.
    With "control", members accept a planned turn at any time, and it restarts the times, as if LDG-016 did not speak of it. With "polite", the honest writer gives way each time."""
    begin = datetime.datetime(2027, 3, 1)
    when = lambda second: (begin + datetime.timedelta(seconds=second)).strftime("%Y-%m-%dT%H:%M:%SZ")
    empty, unix = {"size": "0", "root": raw_digest(b"")}, int((begin - ledger.START_OF_TIME).total_seconds())

    class Careless(ledger.Member):
        def _silent_since(self, at, passed):
            return super()._silent_since(at, passed) if self.asked == "silent" else core.instant("9999-01-01T00:00:00Z")

        def ask_turn(self, record, at, passed=None, **more):
            self.asked = record["reason"]
            return super().ask_turn(record, at, passed, **more)
    for members, quorum in ((4, 3), (7, 5), (10, 7), (13, 9), (13, 7)):
        for silent in (300, 3600):
            bad, longest = members - quorum, 0
            names = ["w%02d" % i for i in range(members)]
            writers = names[:bad + 1]
            term = {"type": "wwap.book", "version": 1, "book": "b", "term": "0", "writers": writers, "members": names, "quorum": quorum, "pulse_seconds": 86400, "silent_seconds": silent, "issued_at": when(0), "carried": None, "standby": None, "rescue": None}
            limit = int(ledger.grace(term).total_seconds())
            for run in range({None: runs, "polite": 3}.get(control, 1)):
                source, step = random.Random(run), 20
                honest = (Careless if control == "control" else ledger.Member)(names[-1], term)  # stands for all of them, because they all hear the same
                passed, second, present, base, last = 0, 0, writers[0], 0, -10 ** 9
                until, gave = 0, False

                def ask(who, reason, signed_by, ahead=0, shown=True):
                    record = {"type": "wwap.turn", "version": 1, "book": "b", "term": "0", "epoch": str(unix + second), "writer": who, "start": empty, "last_covered": None, "reason": reason, "issued_at": when(second + ahead)}
                    try:
                        honest.ask_turn(record, when(second), when(passed), signed_by=signed_by)
                    except core.Refused:
                        return False
                    if not shown:
                        return True
                    honest.turned(record, [{"statement": "turn", "subject": digest(record), "issuer": x, **empty, **{m: record[m] for m in ("book", "term", "epoch")}} for x in names])
                    return True

                def trick(who, reason, signed_by):
                    return ask(who, reason, signed_by, 300) or ask(who, reason, signed_by)
                while second < 3 * limit and present != writers[-1]:
                    free = passed + silent + (bad - base - 1) * silent // 4  # from here on the honest writer can follow
                    late = second + step >= max(free, until) and (gave or not run % 3) if run % 2 == 0 else source.random() < 0.02
                    follower = source.randrange(bad) if run else base + 1
                    if run % 3 and (control == "polite" or not gave) and max(free, until) - step <= second < max(free, until) + step and any(ask(w, "silent", [w], ahead, False) for w in writers[:bad] for ahead in (0, 300)):
                        until, gave = second + silent // 4, True
                    if follower < bad and late and trick(writers[follower], "silent", [writers[follower]]):
                        present, base, passed, last, until, gave = writers[follower], follower, second, second, 0, False
                    elif second - last >= (240 if not run else source.randint(20, 400)) and (control == "control" or second < passed + silent):
                        follower = writers[0] if not run else source.choice(writers[:bad])
                        if control != "polite" and trick(follower, "planned", [present, follower]):
                            present, last, passed = follower, second, second if control else passed
                    if second >= until and ask(writers[-1], "silent", [writers[-1]]):
                        present = writers[-1]
                    second += step
                longest = max(longest, second)
            print(f"{members} members, quorum {quorum}, silent_seconds {silent}: " + ("the dishonest writers stay for good" if longest >= 3 * limit else f"an honest writer follows after at most {longest} seconds") + f", and a date passes after {limit}", flush=True)


def votes(control=None, runs=100):
    """How long several honest writers disturb each other. The writer is lost, and from second 0 on every other one may follow, because the members were cut off for a while. All ask within the first second. A message takes 50 to 200 milliseconds and a
    signature 0.43 seconds. An epoch is the number of the second. A member signs each turn with a higher epoch until it follows a writer, but at most three of the same writer in 75 seconds (LDG-016, point 6). Who gets no quorum waits as LDG-016 says before it asks again. With "control", it asks again at once."""
    for members, quorum, writers in ((4, 3, 2), (4, 3, 3), (7, 5, 3), (13, 9, 5)):
        times, most, never = [], 0, 0
        for run in range(runs):
            source, serial = random.Random(run), iter(range(10 ** 9))
            given = {}
            promised, busy, follows, epochs, answers, tries, done = [0] * members, [0.0] * members, [False] * members, [0] * writers, [None] * writers, [0] * writers, None
            line = [(source.random(), next(serial), "ask", writer, 0, 0, True) for writer in range(writers)]
            send = lambda at, *what: heapq.heappush(line, (at + source.uniform(0.05, 0.2), next(serial), *what))
            heapq.heapify(line)
            while done is None and line[0][0] < 600:
                now, _, kind, writer, member, epoch, yes = heapq.heappop(line)
                if kind == "ask":
                    if int(now) + 1 == epochs[writer]:  # the same second
                        heapq.heappush(line, (float(epochs[writer]), next(serial), "ask", writer, 0, 0, True))
                        continue
                    epochs[writer], answers[writer], tries[writer] = int(now) + 1, {"turn": [], "head": []}, tries[writer] + 1
                    for x in range(members):
                        send(now, "turn", writer, x, epochs[writer], True)
                elif kind in ("turn", "head"):  # a member gets the question for a turn, or the first checkpoint of a writer with a valid turn
                    good, begins = epoch > promised[member] and not follows[member] if kind == "turn" else epoch == promised[member], max(now, busy[member])
                    if good and kind == "turn":
                        before = given.setdefault((member, writer), [])
                        good = sum(now - at < 300 / 4 for at in before) < ledger.TURNS_A_QUARTER
                        before += [now] * good
                    if good:
                        promised[member], follows[member], busy[member] = epoch, kind == "head", begins + 0.43
                    send(begins + 0.43 * good, "to " + kind, writer, member, epoch, good)
                elif epoch == epochs[writer]:
                    said = answers[writer][kind[3:]]
                    said.append(yes)
                    if yes and sum(said) == quorum:
                        done = now if kind == "to head" else None
                        for x in range(members) if kind == "to turn" else ():
                            send(now, "head", writer, x, epoch, True)
                    elif not yes and said.count(False) == members - quorum + 1:
                        heapq.heappush(line, (now + (0 if control else source.uniform(0, 300 / 4)), next(serial), "ask", writer, 0, 0, True))
            never, most = never + (done is None), max(most, sum(tries))
            times.append(600 if done is None else done)
        print(f"{members} members, quorum {quorum}, {writers} writers at once: {never} of {runs} runs have no writer after 10 minutes. The others need {sorted(times)[runs // 2]:.0f} seconds (median) and at most {max([t for t in times if t < 600], default=0):.0f}, with at most {most} turns", flush=True)


def returns(runs=40, steps=400):
    """Random steps of section 4.1 in one book, with payments and money on hold between 6 people, all with the reference. The bank is counted beside the book. After every entry the sums have to agree, and a return may change only its own account.
    For each return the writer also tries to take the money from somebody else, to spare the owner, and to enter another step first. Some returns are above the payment, some orders leave after they were refused, and sometimes money is stolen from the bank."""
    unit, cap, done = {"asset_id": "test:credit", "exponent": 2}, 500, dict.fromkeys(("entries", "waits", "used", "final", "taken back", "late", "above the payment", "wrong refused", "too much early", "left", "not left", "left after all", "collected", "stolen", "filled"), 0)
    book_name, witness, keeper, *people = [raw_digest(("returns " + x).encode()) for x in ("book", "witness", "keeper", "a", "b", "c", "d", "e", "f")]
    rules = {"entries_per_day": 10 ** 6, "accounts_per_day": 10 ** 6, "opens_with": [], "prices": [], "reversible": [{**unit, "amount": str(cap)}], "owed_for_seconds": 3600, "witnesses": [{"account": "bank", "identity": witness}], "witnesses_needed": 1, "limits": []}
    own, waiting, used, missing = ("own", "free"), ("reversible", "held"), ("reversible", "free"), ("missing", "free")
    most = 0
    for run in range(runs):
        source, book, papers, hour, bank, earned, payments, numbers = random.Random(run), ledger.Book(book_name), {}, 0, 0, 0, [], iter(range(10 ** 6))
        when = lambda h: (datetime.datetime(2027, 3, 1) + datetime.timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ")
        has = lambda who, part="free": int(book.get("balance", who, part, *unit.values()).get("delta", "0"))
        known = lambda what: {"name": what, "last": book.get("name", what).get("position"), "until": None}

        def signed(kind, **k):
            record = {"type": "wwap." + kind, "version": 1, "issuer": witness, "book": book_name, "issued_at": when(hour), "signatures": [], **k}
            papers[digest(record)] = record
            return record

        def enter(records, names, moves, by=None, results=()):
            sums = {}
            for account, part, change in moves:
                sums[account, part] = sums.get((account, part), 0) + change
            entry = {"type": "wwap.entry", "version": 1, "book": book_name, "position": str(book.size), "kind": "post", "records": sorted(map(digest, records)), "names": sorted(names, key=lambda n: n["name"]), "spent": [], "by": by, "from": None, "to": None, "limits": [], "results": list(results),
                     "since": None, "nonce": "n", "recorded_at": when(hour), "postings": [{"account": a, "part": p, **unit, "delta": str(x)} for (a, p), x in sorted(sums.items()) if x]}
            ledger.check_papers(book, entry, papers, rules, writers=[keeper])
            ledger.check_rules(book, entry, rules)
            book.enter(entry)
            done["entries"] += 1

        def attempt(code, *entry, **k):
            try:
                enter(*entry, **k)
            except core.Refused as error:
                assert error.code in code, error
                return False
            return True

        def last_step(payment, place=own):
            """The entry that makes a payment final, or that lets it be used."""
            record, left, _ = payment
            stands = book.payment(record)[0]
            return [record], [known(record["name"])], [(*place, -left), (*stands, left)] + ([(record["account"], "held", -left), (record["account"], "free", left)] if stands == waiting else [])
        for _ in range(steps):
            hour += source.randint(0, 30)
            act, who, amount = source.choice(("in", "in", "pay", "pay", "hold", "end", "end", "back", "back", "out", "collect", "fill", "fill", "steal")), source.choice(people), source.randint(1, 200)
            if act == "in":
                until, how = when(hour + source.choice((-1, 24, 1300))), source.choice(("held", "free"))
                record = signed("paid-in", name="outside:bank/%d" % next(numbers), account=who, amount={**unit, "amount": str(amount)}, rule="invented", reversible_until=until)
                place = own if until <= when(hour) else ("reversible", how)
                now = [int(row[m]) for row in book.outside() for m in ("reversible", "missing")]
                if attempt(("FUNDS_NOT_AVAILABLE",), [record], [known(record["name"])], [(*place, -amount), (who, place[1], amount)]):
                    bank += amount
                    payments.append([record, amount, 0])
                    done["final" if place == own else "waits" if how == "held" else "used"] += 1
                    assert place != used or sum(now) + amount <= cap
                else:
                    assert place == used and sum(now) + amount > cap
                    done["too much early"] += 1
            if act in ("pay", "hold"):
                order = signed("acceptance", audience=keeper, caller=who, operation_key=str(next(numbers)))
                attempt(("FUNDS_NOT_AVAILABLE",), [order], [known(ledger.begins(order)[0])], [(who, "free", -amount), (source.choice(people) if act == "pay" else keeper, "free" if act == "pay" else "held", amount)], by=who)
            if act == "end" and payments:  # the last step of a payment, whether its time has come or not
                payment = source.choice(payments)
                if payment[1] and book.payment(payment[0])[0] != own:
                    assert attempt(("NOT_CURRENT",), *last_step(payment)) == (when(hour) >= payment[0]["reversible_until"])
            if act == "back" and payments:
                payment = source.choice(payments)
                record, left, owes = payment
                part = left if source.random() < 0.5 else source.randint(1, left + 20)
                if part:
                    owner, stands = record["account"], book.payment(record)[0]
                    counts, other = min(part, left) if stands != own else 0, source.choice([p for p in people if p != record["account"]])
                    waits = counts if stands == waiting else 0
                    falls = min(counts - waits, has(owner))
                    paper = signed("paid-out", name="outside:bank/%d" % next(numbers), account=owner, amount={**unit, "amount": str(part)}, rule="invented", **{"for": digest(record)})
                    names, first = [known(paper["name"]), known(record["name"])], [(*stands, counts), (*own, part - counts)]
                    right = first + [(owner, "held", -waits), (owner, "free", -falls), (*missing, waits + falls - part)]
                    for wrong in ([(other, "free", -part)], [(*missing, -part)] if waits + falls else [(owner, "free", -part)]):
                        assert not attempt(("BINDING_MISMATCH",), [paper, record], names, first + wrong), "the writer chose who pays"
                        done["wrong refused"] += 1
                    if stands != own and left:
                        assert not attempt(("NOT_CURRENT",), *last_step(payment)), "the last step was entered before the return"
                    before = {key: row for key, row in book.rows.items() if row["row"] == "balance" and row["account"] in people + [keeper] and (row["account"] != owner or stands == own)}
                    enter([paper, record], names, right)
                    assert before == {key: row for key, row in book.rows.items() if key in before}, "somebody else paid"
                    bank, payment[1], payment[2] = bank - part, max(0, left - part), owes + counts - waits - falls
                    done["taken back"], done["late"], done["above the payment"] = done["taken back"] + 1, done["late"] + (stands == own), done["above the payment"] + (part > left)
                    assert not attempt(("NOT_CURRENT",), [paper, record], names, right), "one return twice"
            if act == "out":
                order = signed("payment", payment_id="p%d" % next(numbers), issuer=who, record_keeper=keeper, payee=keeper, amount={**unit, "amount": str(amount)}, expires_at=when(hour + 48), extensions={"book/1": {"book": book_name, "fee": "0"}, "pay-out/1": keeper}, critical_extensions=["book/1", "pay-out/1"], **{"for": None})
                matter = ledger.name_of(["wwap.payment", who, order["payment_id"]])
                result = lambda text: [{"type": "wwap.payment-result", "issuer": keeper, "payment_digest": digest(order), "result": text}]
                leaves = lambda: signed("paid-out", name="outside:bank/%d" % next(numbers), account=who, amount=order["amount"], rule="invented", **{"for": digest(order)})
                refuses = lambda: attempt(("NOT_CURRENT",), [order], [known(matter)], [(who, "held", -amount), (who, "free", amount)], results=result("refused"))
                if attempt(("FUNDS_NOT_AVAILABLE",), [order], [known(matter)], [(who, "free", -amount), (who, "held", amount)], by=who):
                    if source.random() < 0.7:
                        paper = leaves()
                        assert not refuses(), "refused although it left"
                        enter([paper, order], [known(paper["name"]), known(matter)], [(who, "held", -amount), (*own, amount)], results=result("booked"))
                        bank, done["left"] = bank - amount, done["left"] + 1
                    else:
                        assert refuses()
                        done["not left"] += 1
                        if source.random() < 0.3:
                            paper = leaves()
                            enter([paper, order], [known(paper["name"]), known(matter)], [(*missing, -amount), (*own, amount)])
                            bank, done["left after all"] = bank - amount, done["left after all"] + 1
                    paper = leaves()
                    if done["left"] and book.ordered(matter) != "refused":
                        assert not refuses() and not attempt(("NOT_CURRENT",), [paper, order], [known(paper["name"]), known(matter)], [(*missing, -amount), (*own, amount)]), "one order twice"
            if act == "collect":
                for payment in payments:
                    owner, some = payment[0]["account"], min(payment[2], has(payment[0]["account"]))
                    if some:
                        needs = min(some, -has("missing"))
                        assert not attempt(("BINDING_MISMATCH", "FUNDS_NOT_AVAILABLE"), [payment[0]], [known(payment[0]["name"])], [(owner, "free", -payment[2] - 1), (*own, payment[2] + 1)])
                        enter([payment[0]], [known(payment[0]["name"])], [(owner, "free", -some), (*missing, needs), (*own, some - needs)])
                        payment[2], done["collected"], earned = payment[2] - some, done["collected"] + 1, earned + some - needs
                        break
            if act == "steal" and bank > amount and source.random() < 0.3:
                record = signed("paid-out", name="outside:bank/%d" % next(numbers), account="missing", amount={**unit, "amount": str(amount)}, rule="invented", **{"for": None})
                enter([record], [known(record["name"])], [(*own, amount), (*missing, -amount)])
                bank, done["stolen"] = bank - amount, done["stolen"] + 1
            if act == "fill" and has("missing") < 0:
                some, needs = 2 * amount, min(2 * amount, -has("missing"))
                record = signed("paid-in", name="outside:bank/%d" % next(numbers), account="missing", amount={**unit, "amount": str(some)}, rule="invented", reversible_until=when(hour))
                enter([record], [known(record["name"])], [(*own, -needs), (*missing, needs)])
                bank, earned, done["filled"] = bank + some, earned + some - needs, done["filled"] + 1
            owed = sum(has(p, part) for p in people + [keeper] for part in ("free", "held"))
            assert bank - earned == -sum(has(*place) for place in (own, used, waiting)) and owed == bank - earned - has("missing"), "the book and the bank do not agree"
            assert all(has(p, part) >= 0 for p in people for part in ("free", "held")), "below zero"
            most = max(most, -has("missing"))
    print(f"{runs} runs with {steps} steps: " + ", ".join(f"{number} {what}" for what, number in done.items()) + f". Most that was missing at one moment: {most}, with {cap} in the rules")


if __name__ == "__main__":
    {"scale": scale, "model": model, "payments": payments, "waits": waits, "votes": votes, "returns": returns}[sys.argv[1]](*sys.argv[2:])
