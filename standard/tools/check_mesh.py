"""How the vectors of mesh.md are checked. GROUPS names the profiles that need each file, and STEPS explains the step words. A profile that includes another one needs the files of both."""
import wwap_core as core
import wwap_mesh as mesh
from wwap_core import raw_digest, seconds


def _steps(subject, steps, records=None):
    """Each step calls the method that has its name. Steps without a result give accepted."""
    out = []
    for step in steps:
        given = {k: (records or {}).get(v, v) if isinstance(v, str) else v for k, v in step.items() if k not in ("do", "expect")}
        try:
            result = getattr(subject, step["do"].replace("-", "_"))(**given)
            out.append({"accepted": True} if result is None else result)
        except core.Refused as error:
            out.append({"error": error.code})
    return out


def _bytes(given):
    return bytes.fromhex(given) if isinstance(given, str) else bytes.fromhex(given["repeat"]) * given["times"]


def names(case, _):
    return {"object": mesh.check_name(case["name"], _bytes(case["bytes"]))}


def copies(case, records):
    evidence = [records[n] for n in case["evidence"]]
    state = core.identity_state([r for r in evidence if r["type"] == "wwap.identity"])
    delegations = [r for r in evidence if r["type"] == "wwap.delegation"]
    record = mesh.clean_copy([records[n] for n in case["copies"]], {**state["keys"], **{d["key"]["key_id"]: d["key"] for d in delegations}})
    core.check_signer(record, state, case["at"], delegations)
    return {"key_ids": [s["key_id"] for s in record["signatures"]]}


def keys(case, _):
    if "record" in case:
        if "earlier" in case:
            return {"old_keys": [list(pair) for pair in mesh.old_keys(case["earlier"], case["record"])]}
        return {"keys": [list(pair) for pair in mesh.keys_of(case["record"], case.get("book"))]}
    if "topic" in case:
        mesh.need(core.fits(case["topic"], "mesh.topic"), "MALFORMED", "topic")
        parts = case["topic"].split("/")
        return {"listed_under": ["/".join(parts[:n]) for n in range(3, len(parts) + 1)]}
    return {"key": mesh.key(case["kind"], case["value"])}


def regions(case, _):
    if "text" in case:
        return {"bits": mesh.region(case["text"])[1]}
    if "key" in case:
        return {"region": mesh.cut(case["key"], case["bits"])}
    if "neighbour" in case:
        return {"region": mesh.neighbour(case["own"], case["neighbour"])}
    return {"shared_bits": mesh.shared(case["a"], case["b"]), "a_inside_b": mesh.inside(case["a"], case["b"])}


def _numbers(count):
    return [raw_digest(b"%d" % i) for i in range(count)]


def roots(case, _):
    return {"root": mesh.root(_numbers(case["count"]))}


def paths(case, _):
    if "tiles" in case:
        mesh.check_path(case["name"], case["index"], case["count"], bytes.fromhex(case["tiles"]), case["root"])
        return {"accepted": True}
    return {"tiles": mesh.path(_numbers(case["count"]), case["index"]).hex()}


def earlier_roots(case, _):
    longer = mesh.rows(_numbers(case["longer"]))
    continues = mesh.earlier_root(case["shorter"], longer) == case["root"]
    return {"continues": continues}


def feeds(case, _):
    return mesh.follow(case["seen"], case["head"], _numbers(case["names"]) if case["names"] else [], case["missing"], case["at"], case.get("kept", ()))


def files(case, _):
    return mesh.pieces(_bytes(case["bytes"]))


def forms(case, _):
    mesh.check_form(core.parse(core.canonical(case["record"])), case["expected_type"])
    return {"accepted": True}


class _Store(mesh.Store):
    def evidence_arrives(self, signers):
        self.signers = self.signers + signers
        return {"accepted": True}

    def dropped(self, record):
        del self.listed[core.digest(record)]

    def offered(self, record, at, by=None, book=None):
        result = self.take(record, at, by, book)
        return {k: v for k, v in result.items() if k != "name"}

    def asked(self, question, at):
        found = self.find(question, at)
        return {"items": [item["name"] for item in found["items"]], "with": len(found["with"]), "more": found["more"], "covers": found["covers"], **found.get("extensions", {})}

    def refuse(self, about, at, until=None, reason=None):
        self.decide(about, at, until=until, reason=reason)

    def keep_by_choice(self, about, at):
        self.decide(about, at, keep=True)

    def refusal_ends(self, about, at):
        self.end(about, at)

    def get_object(self, name, at):
        self.get(name, at)

    def agrees_to_keep(self, file, pieces):
        self.agree(file, pieces)

    def offered_object(self, name, at):
        return {k: v for k, v in self.take_object(name, at).items() if k != "name"}

    def new_revision(self, listing, entries, at, agreed=False, classes=None):
        return self.follow(listing, entries, at, agreed, classes)

    def leave_list(self, issuer, listing_id, at):
        self.leave(issuer, listing_id, at)

    def offered_many(self, record, count, at):
        """So many listings that differ only in listing_id."""
        for i in range(count):
            assert self.take({**record, "listing_id": f"offer-{i}"}, at)["status"] == "kept"


def slots(case, records):
    store = _Store(signers=case.get("signers"))
    out = _steps(store, case["steps"], records)
    assert all(set(row) <= {"type", "issuer", "slot", "until", "keys"} for row in store.met.values())
    return out


def refusal_lists(case, _):
    return {"entries": len(mesh.refusal_list(case["listing"], case["file"].encode() if isinstance(case["file"], str) else _bytes(case["file"])))}


class _Reports(_Store):
    """A node with its store and its reports."""

    def __init__(self, room, acts_on):
        super().__init__()
        self.reports = mesh.Reports(self, room, acts_on)

    def reported(self, report, group, at):
        reply = self.reports.report(report, group, at)
        assert core.fits(reply, "body.report-reply") and reply["report_id"] == report["report_id"]
        return {k: v for k, v in reply.items() if k != "report_id"}

    def reported_many(self, report, group, count, at):
        """So many reports that differ only in report_id. The states that they brought."""
        out = []
        for i in range(count):
            try:
                out.append(self.reports.report({**report, "report_id": f"{group.replace('/', '-')}-{i:020d}"}, group, at)["state"])
            except core.Refused as error:
                out.append(error.code)
        return {word: out.count(word) for word in dict.fromkeys(out)}

    def operator_decides(self, about, refuse, at, text=None, reason=None):
        self.reports.decided(about, refuse, at, text, reason)


def reports(case, records):
    if "answers" in case:
        return {"sends_to": mesh.report_to(case["class"] == "objection", case["returned"], case["answers"])}
    return _steps(_Reports(case["room"], case.get("acts_on", ())), case["steps"], records)


class _Advisories(mesh.Advisories):
    def advisory_arrives(self, notice, at, by=None, feed=None, brought_by=None):
        mesh.need(core.fits(notice, "wwap.notice"), "MALFORMED", "notice")
        self.arrives(notice, at, by, feed)

    def many_arrive(self, notice, count, at, feed=None):
        """So many advisories that differ from this one only in name and issued_at. The first has the instant at, and each other one comes a second later."""
        for i in range(count):
            when = (core.instant(at) + i * core.DAY / 86400).strftime("%Y-%m-%dT%H:%M:%SZ")
            value = {**notice["extensions"]["advisory/1"], "name": f"w{i:04d}"}
            self.arrives({**notice, "issued_at": when, "subject": raw_digest(core.canonical(value)), "extensions": {"advisory/1": value}}, when, feed=feed)

    def kept_of(self, issuer, names, at):
        state = self.state(at)
        kept = [x["name"] for x in state["kept"] if x["issuer"] == issuer]
        return {"kept": len(kept), "of_these": [name for name in names if name in kept], "effects": state["effects"], "told": state["told"]}


def advisories(case, _):
    if "notice" in case:
        return {"fits": mesh.advisory(case["notice"]) is not None}
    return _steps(_Advisories(case.get("suites", ["ml-dsa-65", "slh-dsa-shake-128s"])), case["steps"])


def finds(case, records):
    if "after" in case:
        return {"from": mesh.resume({**case["question"], "after": case["after"]}, case["order"])}
    if "part" in case:
        return {"last_part": mesh.question_part(case["question"])}
    store = _Store(**case["node"])
    for name in case["received"]:
        result = store.take(records[name], case["at"])
        assert result["status"] == "kept", (case["id"], result)
    found = store.find(case["question"], case["at"])
    if "pages" in case:
        pages = [found]
        while pages[-1]["more"]:
            pages.append(store.find({**case["question"], "after": pages[-1]["next"]}, case["at"]))
        return {"pages": [[item["name"] for item in page["items"]] for page in pages]}
    return {**found, "next": found["next"].split(".")[2]}


def founds(case, _):
    return {"used": mesh.check_found(case["question"], case["body"], case["asked"], case["at"])}


def filters(case, records):
    return {"matches": mesh.matches(case["filter"], records[case["listing"]])}


def bodies(case, _):
    if case["operation"] == "report":
        mesh.check_report(case["body"], case.get("reply"))
        return {"accepted": True}
    if case["operation"] == "get":
        return {"object": mesh.check_get(case["body"], case["reply"])}
    if "reply" in case:
        mesh.check_put_reply(case["body"], case["reply"])
        return {"accepted": True}
    body = case["body"]
    if "fill" in case:  # large objects, without printing them
        body = {**body, "objects": body["objects"] + [core.b64(bytes([i]) * size) for i, size in enumerate(case["fill"])]}
    return {"names": mesh.check_put(body)}


def levels(case, _):
    if "contacts" in case:
        return {"near": mesh.near(case["contacts"], case["region"], case["reference_bits"], case["drawn"])}
    if "regions" in case:
        return {"reference_bits": mesh.reference_bits(case["own"], case["regions"])}
    rank = lambda have: mesh.level(have, case["region"], case["reference_bits"])
    order = sorted(set(map(rank, case["nodes"])), reverse=True)
    return {"order": [[have for have in case["nodes"] if rank(have) == x] for x in order], "fitting": [have for have in case["nodes"] if mesh.fitting(have, case["region"], case["reference_bits"])]}


def addresses(case, _):
    return {"group": mesh.group(case["binding"], case["address"]), "allowed": case["address"] is None or mesh.allowed(case["address"], case.get("came_from"), case.get("opened", False))}


def contacts(case, _):
    if "former_seconds" in case:
        return {"forgotten": mesh.forgotten(case["former_seconds"])}
    if "questions" in case:
        return {"loses_place": mesh.loses_place(case["questions"], case["another_answers"])}
    if "at" in case:
        address, pins = mesh.expected(case["at"], case["address"], case["local"])
        return mesh.prove(pins, case["tls_key"], True, address, case["signed_fresh_nonce"], True)
    if "new" in case:
        after = mesh.add_contact(case["own"], case["contacts"], case["new"])
        retained = {item["id"] for item in after}
        name = case["new"]["id"]
        return {"kept": name in retained,
                "dropped": [c["id"] for c in case["contacts"] if c["id"] != name and c["id"] not in retained]}
    return mesh.prove(case["pins"], case["tls_key"], case["records_verified"], case["address_in_record"], case["signed_fresh_nonce"], case["answered"])


class _Known(mesh.Known):
    def loses_its_place(self, node):
        self.lose(node)

    def introduced(self, nodes, source, pack=False):
        self.introduce(nodes, source, pack)
        return self.view(nodes)

    def named_by(self, nodes, by):
        self.named(nodes, by)
        return self.view(nodes)

    def records_from(self, nodes, by=None, group=None):
        self.record(nodes, by, group)
        return self.view(nodes)

    def named_many(self, count, by):
        self.named([f"{by}-{i}" for i in range(count)], by)
        return {"places": len(self.waiting)}

    def records_of_strangers(self, count, groups):
        for i in range(count):
            self.record([f"stranger-{i}"], group=f"g{i % groups}")
        return {"places": len(self.waiting)}

    def next_candidate(self, drawn, proves=(), waits=(), no_place=(), busy=()):
        return {"tried": self.turn(drawn, proves, waits, no_place, busy)}

    def addresses(self, node, at, person):
        return {"tried": self.named_at(node, at, person)}

    def view(self, nodes):
        return {"sources": {n: sorted(self.sources[n]) for n in nodes if n in self.sources}}


def sources(case, _):
    return _steps(_Known(), case["steps"])


def states(case, _):
    returns = case["returned"] if "returned" in case else case["read_back"]
    return mesh.node_state(case["on"], case["contacts"], case["own_record"], returns, case.get("confirmed", 0))


class _Attempts(mesh.Attempts):
    def many_prove(self, address, count, at):
        """So many different nodes at different paths, one after another."""
        return {"opened": sum(self._opened(address, at, f"node {i}") and self.proved(address, f"node {i}", f"node {i}", at) is None for i in range(count))}

    def many_fail(self, address, count, at):
        """The same without a proof."""
        return {"opened": sum(self._opened(address, at, f"dead {i}") and self.failed(address, f"dead {i}", f"dead {i}") is None for i in range(count))}

    def _opened(self, address, at, name):
        try:
            return self.try_host(address, at, name=name, node=name) is None
        except core.Refused:
            return False


def attempts(case, _):
    if "heard" in case:
        return {"ends": mesh.attempt_ends(case["heard"], case["wait"], case.get("error"))}
    if "attempts" in case:
        return {"begins": mesh.begins(case["attempts"])}
    if "failures" in case:
        return {"longest_wait": mesh.longest_wait(case["failures"])}
    if "drawn_wait" in case:
        return {"tried": mesh.tries_again(case["drawn_wait"], case["passed"], case["it_connects"], case.get("network_returned", False), case.get("live", 1))}
    return _steps(_Attempts(), case["steps"])


class _Clock(mesh.Clock):
    def starts_again(self, wall, forward):
        self.__init__(self.stored, wall, forward)

    def clocks(self, wall, forward, contacts=(), others=()):
        return self.see(wall, forward, contacts, others)

    def confirm_time(self):
        self.confirm()

    def question(self, sign):
        return {"as_of": self.answer(sign)}


def clocks(case, _):
    return _steps(_Clock(case["stored"], case["wall"], case["forward"]), case["steps"])


def lookups(case, _):
    return mesh.lookup(case["region"], case["reference_bits"], case["starts"], case["network"], case.get("listings_wanted"), case.get("proven", {}), case.get("own_revision"))


def repairs(case, _):
    if "own_records" in case:
        return mesh.offer_together(case["own_records"], case["receiver"], case["refuses"], case["left"], case.get("passed_over", ()), case.get("key"))
    if "answered" in case:
        return mesh.publish(case["key"], case["reference_bits"], case["answered"])
    if "last" in case:
        return dict(zip(("from", "region"), mesh.copy_source(case["own"], case["contacts"], case["last"])))
    if "drawn" in case:
        return {"region": mesh.first_region(case["known"], case["regions"], case["drawn"])}
    if "passed" in case:
        return {"next": mesh.next_neighbour(case["own"], (), case["passed"], case.get("waits", {}), case.get("soon", ()))}
    if "offered_record" in case:
        return mesh.takes(case["own"], case["store"], case["room"], case["offered_record"])
    if "store" in case:
        return mesh.make_room(case["own"], case["store"], case["room"])
    if "turns" in case:
        checked = []
        for own in case["turns"]:
            checked.append(mesh.next_neighbour(own, checked))
        return {"checked": checked}
    if "neighbour" in case:
        records = case["records"] if type(case["records"]) is int else mesh.region_size(case["own"], case["records"])
        return mesh.check_neighbour(case["own"], case["neighbour"], case["contacts"], case["candidates"], case["low"], records, case["room"])
    size = (mesh.region_size(case["own"], case["records"]), case["room"]) if "records" in case else ()
    return {"region": mesh.narrow(case["own"], case["contacts"], case.get("drawn_half", 0), *size)}


class _Coverage(mesh.Coverage):
    def started_new(self, at):
        self.hold_back(self.own, at)

    def started_from_old_copy(self, at):
        self.hold_back(self.own, at)

    def contact_until(self, begin, end):
        for at in range(begin, end + 1, 900):
            self.contact(at)

    def widened(self, region, at):
        self.widen(region, at)

    def copied_from(self, region, node, more, at, covers=True):
        self.copied(region, node, covers, more, at)

    def contact_is_gone(self, node):
        self.loses(node)

    def covers(self, regions, at):
        return {"covers": [self.answer(region, at) for region in regions]}

    def own_record_seen(self, revision, remembered, at):
        return self.own_record(int(revision), int(remembered), at)


def restarts(case, _):
    return _steps(_Coverage(case["own"]), case["steps"])


def timers(case, _):
    if "first_contact" in case:
        new = mesh.is_new(case["actions"], case["before_the_start"], case["live"], case["copies"])
        return {"at_once": mesh.at_once(new, case["actions"], case["copies"])}
    if "met" in case:
        return mesh.first_offers(case["first_turn"], case["key"], case["met"], case["found_by_lookup"], case.get("chooses", False))
    if "since" in case:
        return {"asks_for_notices": mesh.copies_notices(case["since"], case["others_wait"])}
    if "copies" in case:
        return {"new": mesh.is_new(case["actions"], case["before_the_start"], case["live"], case["copies"], case.get("before_the_card"))}
    if "copies_and_refusals" in case:
        return {"publishes": mesh.fewest(case["copies_and_refusals"])}
    if "contacts_then" in case:
        return {"due": mesh.looks_again(case["known_copies"], case["contacts_then"], case["contacts_now"], case["last_time"])}
    for member, after in (("returned", mesh.reads_back_after), ("brought", mesh.copies_after), ("checks", mesh.checks_after)):
        if member in case:
            return {"waits": [after(case[member][:n]) for n in range(len(case[member]) + 1)]}
    if "asks_one_of" in case:
        return dict(zip(("asked", "region"), mesh.ask_contact(case["own"], case["asks_one_of"], case.get("alone", False))))
    if "former_contacts" in case:
        return {"tried": mesh.tries(case["candidates"], case["former_contacts"], case["last_one"])}
    if "ran_last" in case:
        return {"only_by_timer": mesh.only_by_timer(case["ran_last"])}
    if "moved" in case:
        return {"wait": mesh.wait_range(case["live"], case["moved"], case["new"], case.get("leaves", False), case.get("first", False))}
    if "life" in case:
        return {"signs_next": mesh.signs_next(case["life"], case["withdrawn"], case.get("delegation"))}
    if "passed" in case:
        return {"after": mesh.publish_after(case["passed"], case["withdrawn"])}
    if "readings" in case:
        return {"waits": [mesh.reads_back_after([8] * n) for n in range(case["readings"])]}
    if "due" in case:
        out, waiting, due = [], list(case["waiting"]), dict(case["due"])
        for now in case["turns_at"]:
            name = mesh.next_key(waiting, due, now)
            waiting = waiting[1:]
            due.pop(name, None)
            out.append(name)
        return {"keys": out}
    last, out, few = case["last"], [], case.get("done", 0)
    for turn in range(case["turns"]):
        task = mesh.next_task(last, case["work"], case["live"], few, case["new"] and turn < case.get("new_for", case["turns"]), case.get("first", False) and turn == 0)
        few += case["live"] < 4
        last = task if type(task) is int else last
        out.append(task)
    return {"tasks": out}


def places(case, _):
    return {"kept": mesh.keep(case["offered"], case["places"], case["own_key"])}


def books(case, records):
    terms = {core.digest(records[n]): records[n] for n in case["listed"]}
    terms.update({f"another {i}": {"term": f"another {i}"} for i in range(case.get("other_terms", 0))})
    record = records.get(case["record"]) if isinstance(case["record"], str) else case["record"]
    mesh.check_book_record(record, core.digest(records[case.get("of", "book")]), terms, case.get("consents", ()), case.get("given", ()), case.get("statements", ()))
    return {"accepted": True}


class _Heads(mesh.Heads):
    def report(self, checkpoint, group, at, tiles=()):
        return {"status": self.offer(checkpoint, group, at, [bytes.fromhex(tile) for tile in tiles])}

    def fetched(self, tiles):
        self.bring([bytes.fromhex(tile) for tile in tiles])

    def offer_record(self, record):
        self.other()

    def term_begins(self, term):
        self.begins(term)

    def rescue_begins(self, record, start):
        self.rescued(record, start)

    def list_heads(self):
        return {"listed": self.listed(), "proof": bool(self.proof)}

    def reporter_looks(self, checkpoint, since, at):
        return {"tell": mesh.unconnected(checkpoint, since, [x for x in (self.newest, *(x[0] for x in self.open)) if x], self.tiles, at)}

    def look(self, at):
        return {"tell": self.hides(at)}


def heads(case, records):
    return _steps(_Heads(), case["steps"], records)


class _Mailbox(mesh.Mailbox):
    def deliver(self, parcel, sender, at):
        return {"status": self.put(parcel, sender, at)}

    def deliver_object(self, object, at):
        return {"status": self.put_object(_bytes(object), at)}

    def get_object(self, name, at):
        self._clear(seconds(at))
        self.get(name)

    def ask_mailbox(self, region, asker, at, limit=None, bytes=None, resume=False):
        if limit is None:
            return {"items": self.find(region, asker, at)}
        answer, self.after = self.page(region, asker, at, self.after if resume else 0, limit, bytes)
        return answer

    def received(self, record, at):
        return {"status": self.delivered(record, at)}

    def get_by_name(self, parcel):
        self.get(core.digest(parcel))


def parcels(case, records):
    return _steps(_Mailbox({name: size for name, size in case["space"].items()}), case["steps"], records)


def packs(case, _):
    return mesh.read_pack(bytes.fromhex(case["bytes"]))


def bundles(case, _):
    if "again" in case:
        return {"second_copy": mesh.bundle_name(bytes.fromhex(case["bytes"])) == mesh.bundle_name(bytes.fromhex(case["again"]))}
    if "me" in case:
        fragments = case.get("fragments") or [case["bytes"]]
        return {"names": mesh.open_bundle([bytes.fromhex(x) for x in fragments], case["me"], case.get("at"))}
    return {"bytes": mesh.bundle(**{**case["bundle"], "payload": bytes.fromhex(case["bundle"]["payload"])}).hex()}


READER, NODE, DIRECTORY, MAILBOX, KEEPER, BPV7, LISTS = (["wwap:" + name] for name in ("mesh-reader/1", "mesh-node/1", "directory/1", "mailbox/1", "keeper/1", "bpv7/1", "refusal-list/1"))
GROUPS = {
    "names": (names, READER), "copies": (copies, READER), "keys": (keys, READER), "regions": (regions, READER), "roots": (roots, READER), "paths": (paths, READER),
    "earlier-roots": (earlier_roots, READER), "files": (files, READER), "feeds": (feeds, READER), "forms": (forms, READER), "founds": (founds, READER), "bodies": (bodies, READER), "levels": (levels, READER),
    "addresses": (addresses, READER), "contacts": (contacts, READER), "sources": (sources, READER), "attempts": (attempts, READER), "clocks": (clocks, READER), "lookups": (lookups, READER),
    "packs": (packs, READER), "slots": (slots, NODE), "refusals": (slots, NODE), "reports": (reports, NODE), "refusal-lists": (refusal_lists, LISTS), "followed-lists": (slots, LISTS), "advisories": (advisories, ["wwap:advisories/1"]), "finds": (finds, NODE), "states": (states, NODE), "repairs": (repairs, NODE), "restarts": (restarts, NODE), "timers": (timers, NODE),
    "places": (places, NODE), "books": (books, NODE + KEEPER), "heads": (heads, NODE + KEEPER), "filters": (filters, DIRECTORY), "parcels": (parcels, MAILBOX), "bundles": (bundles, BPV7),
}
STEPS = {
    "refuse": "The operator refuses what about names. until is the end that it set, and reason the report class, if any",
    "keep-by-choice": "The operator decides to keep what about names",
    "refusal-ends": "The operator ends its refusal or its decision to keep",
    "get-object": "Somebody asks for the object with this name with get. At a mailbox it is a tile or piece of a file",
    "agrees-to-keep": "The operator agrees to keep this file, or the node needs these objects for a book, feed or parcel. pieces has the names of the objects",
    "offered-object": "An object with this name that is no record is offered with put",
    "offered-many": "So many listings are offered that differ from this one only in listing_id (offer-0, offer-1 and so on), and all are kept",
    "new-revision": "A signed revision of a refusal list arrives. Its signature and file have been checked. A withdrawal needs no file and has empty entries. Check its revision against the last applied one. agreed is true when the operator approved it after seeing the impact. classes gives the limit chosen by the operator. When absent, any earlier limit on this list still applies",
    "leave-list": "The operator leaves this list",
    "follow": "The operator follows the advisories that this issuer puts into this feed",
    "leave": "The operator no longer follows this issuer",
    "choose": "The operator sets how many issuers must ask for the same effect",
    "keep": "The operator decides to keep this suite or profile",
    "advisory-arrives": "A verified notice arrives, from anybody. by names the delegation that signed it, and is missing for identity keys. feed is the feed in which the software has found it, and is missing for a copy that it has found in none, from whoever is in brought_by",
    "many-arrive": "So many advisories arrive that differ from this one only in subject, name and issued_at. The names are w0000, w0001 and so on. The first one is issued and arrives at the instant at, and each other one a second later. feed as above",
    "delegation-ends": "The software first holds a revocation or a newer identity record of this issuer that ends this delegation. effective_at is the instant in that record",
    "state": "What the operator can see: the effects that have begun and since when, the suites that the software accepts, the advisories shown so far, those that count, and what it was told. no-effect: enough issuers ask for this and it does nothing. limit: so many advisories of this issuer had to leave",
    "kept-of": "How many advisories of this issuer count, which of these names are among them, the effects, and what the operator was told",
    "reported": "A report arrives from this address group",
    "reported-many": "So many reports arrive from one address group that differ from this one only in report_id, each new across all steps. The answer counts states and error codes",
    "operator-decides": "The operator decides about what was reported on this subject. text goes to those who reported it",
    "offered": "A record is offered with put. by names the delegation that signed it, and is missing for identity keys. book is the name of the book to which a consent belongs",
    "evidence-arrives": "The node now also has the evidence of these signers",
    "asked": "A question arrives. with is the number of records that come with the answer",
    "dropped": "The holder drops this record, because it needs the place",
    "introduced": "A person introduces nodes from this source. pack: it is a pack",
    "loses-its-place": "This contact loses its place",
    "heard-from": "The contact with this name answers. as_of is the time in its answer, wall and forward are the clocks of the node at this moment",
    "named-by": "This contact names nodes in near",
    "named-many": "This contact names so many new nodes. places counts the candidates that are kept in all",
    "records-from": "Verified node records of these nodes arrive from this contact or, without by, from somebody else in this address group",
    "records-of-strangers": "So many verified node records arrive from nodes that are no contacts, in turn from so many address groups. places as above",
    "next-candidate": "An action tries a candidate. drawn is a random order of names, and proves names the nodes that prove their identity when they are tried. waits names those whose next try is not due, busy those that answer BUSY, and no_place those for which MSH-032 has no place or whose host may not be tried now",
    "try-host": "A connection to this resolved address is wanted, and not for a contact at its proven address. given is the instant at which a person gave the address or last asked for it. name is the address in the record, and node the identity that it names. The attempt is open until its end is told, at most 600 seconds. A refusal means that it is not opened now",
    "failed": "The last attempt at this address for this node ended, and nobody proved the identity that was named",
    "asks-signed": "The other side has answered the first question of this attempt, and the signed question of MSH-026 follows. address is the one to which its connection goes",
    "many-prove": "Connections to this many different names at one resolved address are wanted, one after another. Those that are opened end at once, and each one proves another identity",
    "many-fail": "The same, but nobody proves the identity that was named",
    "addresses": "Somebody names a node at these addresses, and person tells whether that was a person. tried has all its addresses in the order in which they are tried",
    "proved": "The other side of the last attempt at this address proved the identity that was named",
    "answers-busy": "The other side of the last attempt at this address answered BUSY. wait is the shortest and the longest time in seconds until it is asked again",
    "clocks": "Compare the wall and forward clocks and the clocks of recent contacts. tell means warn the operator, sign means the node may sign and delete means it may delete expired records",
    "confirm-time": "The operator confirms the time that the wall clock shows",
    "question": "A question arrives. sign tells whether it wants a signed answer. as_of is that of the answer",
    "starts-again": "The node stops and starts again with these clocks and the instant that it has stored",
    "started-new": "The first start. Instants are in seconds from any beginning",
    "started-from-old-copy": "The node starts from a backup or an older copy of its store",
    "contact-until": "A contact answers every 15 minutes from begin to end",
    "store-full": "The store is full, and the node stops copying",
    "store-has-room": "The store has room again, and the node copies again",
    "widened": "The own region grows to this one",
    "copied-from": "A live contact answers a question about this region while the node copies. covers and more are those of the answer, and covers is true when it is missing",
    "contact-is-gone": "This contact is no longer live",
    "covers": "Questions about these regions arrive",
    "own-record-seen": "The node meets a record of its own with this revision and remembers another one",
    "report": "A covered checkpoint of the book is offered from this address group, with these tiles in hexadecimal",
    "reporter-looks": "Whoever first offered this checkpoint at since looks at what the holder lists. tell: its software tells its user that the book hides its history",
    "look": "The holder looks at its unconnected checkpoints. tell: it tells its user that the book hides its history",
    "fetched": "The holder has fetched these tiles by name",
    "offer-record": "Another new record of the book is offered. Nothing is wrong with it under MSH-044",
    "term-begins": "The holder lists the wwap.book record of this term, which ends the one before",
    "rescue-begins": "The holder lists this wwap.book record and the proof that a rescue ended the term before. start is the history from which the rescue goes on, `from` in LDG-061",
    "list-heads": "The checkpoints of the book that the holder returns",
    "deliver": "A parcel arrives from this address group",
    "deliver-object": "A tile or piece of a file arrives with put, from any address group, in hexadecimal or as a pattern that is repeated",
    "ask-mailbox": "A question about this region arrives, signed by asker or anonymous. With limit and bytes, ask for wwap.parcel and give the names in items and with, and more. For resume true use the previous answer's next as after. Otherwise start at the beginning. Each question is fresh",
    "received": "This wwap.held record arrives",
    "get-by-name": "Somebody asks for this parcel with get",
}
