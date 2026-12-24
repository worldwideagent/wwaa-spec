"""Seven joined histories, A to G, across the SDK, the ledger model and the review models.

Run with --sdk PATH. A and B try all 5,040 orders of their seven events. Split them with
--shard 1/10 to 10/10. The classes say which parts are SDK code and which are models. Every
owner runs in one process on one machine, so nothing here is evidence about a deployment.
scenario_controls.py takes one rule away for each scenario and expects a failure.
"""
import argparse
from contextlib import closing, contextmanager, ExitStack
from unittest.mock import patch
from copy import deepcopy
from dataclasses import replace
from itertools import permutations
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
MODEL = HERE.parent / "research/partition-reconciliation/model"

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--sdk", type=Path, required=True)
parser.add_argument("--memory", action="store_true", help="A and B only, no crash durability")
parser.add_argument("--shard", default="1/1")
if __name__ == "__main__":
    args, tests = parser.parse_known_args()
    sdk = args.sdk.resolve()
    memory = args.memory
    shard, total = map(int, args.shard.split("/"))
    if not 1 <= shard <= total <= 5040:
        parser.error("use i/n with 1 <= i <= n <= 5040")
    sys.path[:0] = [str(sdk), str(sdk / "tests")]
else:
    memory = False
    shard = total = 1
sys.path[:0] = [str(HERE), str(MODEL)]

import reconcile as rec
import review_policy as rv
import uncertainty as unc
from test_commerce import Rig, allowed, stay
from test_economic_composition import Book
from wwaa_core import commerce as cm
from wwaa_core.canonical import canonical_bytes
from wwaa_core.ledger import Ledger, verify_inclusion
from wwaa_core.spine import Spine
from wwaa_core.spine_journal import StateJournal, StaleRevision
from wwaa_core.vouch import SHARE_ASSET, SPEC_POOL, ShareClaim


@contextmanager
def databases():
    # Optional fast sweep. Keep a named SQLite database across SDK reconnects.
    with TemporaryDirectory() as path, ExitStack() as handles:
        if memory:
            connect = sqlite3.connect
            keep = {}

            def shared(name, **options):
                local = Path(str(name).split("?")[0]).name
                uri = f"file:{local}?mode=memory&cache=shared"
                if local not in keep:
                    keep[local] = handles.enter_context(closing(connect(uri, uri=True)))
                options["uri"] = True
                return connect(uri, **options)

            handles.enter_context(patch.object(sqlite3, "connect", shared))
        yield Path(path)


def orders(events):
    for i, order in enumerate(permutations(events.split())):
        if i % total == shard - 1:
            yield order


def rows(path, sql):
    with closing(sqlite3.connect(path)) as db:
        return db.execute(sql).fetchall()


class ScenarioA(unittest.TestCase):
    # Source admission and use are local. Terms earn 3 shares on use.
    # The recipe for queuing a replacement and the delay are models.
    def history(self, root, order):
        key = object()
        inbox = Spine(key, object())
        journal = StateJournal(root / "science", "lab", key)
        source = inbox.ingest("lab", "v1")
        self.assertFalse(source.believed)
        v1 = journal.stage("paper", source.payload)
        book = Book(root / "shares")
        claim = ShareClaim("lab/use-1", SPEC_POOL, "author", SHARE_ASSET, 3, 1, "license-1")
        seen = []
        queued = False

        def clear(action, batch="batch"):
            def permit(_, invoice, phase, transition):
                return invoice == claim and any(row[1] == "use" for row in journal.history())
            with book.tx() as db:
                return book.v.clear(db, batch, claim, action, permit)

        def audit():
            # Independent prefix oracle from the requested order.
            earned = ("use" in seen and "admit" in seen[:seen.index("use")]
                      and "withdraw" not in seen[:seen.index("use")])
            active = "admit" in seen and "withdraw" not in seen
            corrected = "queue" in seen and "withdraw" in seen
            self.assertEqual(journal.read("paper"), "v2" if corrected else "v1" if active else None)
            self.assertEqual(journal.read("response"), "v2" if corrected else None)
            self.assertEqual(journal.read("use"), "v1" if active and earned else None)
            self.assertEqual(sum(row[1] == "use" for row in journal.history()), int(earned))
            if "withdraw" in seen:
                with self.assertRaises(StaleRevision):
                    journal.stage("new use", 1, depends=[v1])
            prepared = earned and any(x in ("due", "duplicates", "recover")
                                      for x in seen[seen.index("use")+1:])
            paid = earned and "settle" in seen
            status = book.v.clear_status(book.conn, "batch")
            self.assertEqual(status and status["phase"],
                             "COMMITTED" if paid else "PREPARED" if prepared else None)
            balances = book.check()
            self.assertEqual(balances["hold:clear:batch"], 3 * (prepared and not paid))
            self.assertEqual(balances["author"], 3 * paid)
            credits = book.conn.execute(
                "SELECT delta_shares FROM vouch_postings WHERE account='author'").fetchall()
            self.assertEqual([r[0] for r in credits], [3] if paid else [])

        try:
            for event in (*order, "recover", "settle", "duplicates"):
                seen.append(event)
                if event == "admit" and "withdraw" not in seen:
                    inbox.promote(source.revision, "paper", key)
                    self.assertEqual(inbox.read("paper"), "v1")
                    journal.decide("admit", v1, key)
                elif event == "use":
                    if journal.read_head("paper") == (v1, "v1"):
                        use = journal.stage("use", "v1", depends=[v1])
                        journal.decide("use", use, key)
                    else:
                        with self.assertRaises(StaleRevision):
                            journal.stage("use", "v1", depends=[v1])
                elif event == "withdraw" and journal.read_head("paper"):
                    journal.decide("withdraw", v1, key, retract=True)
                elif event == "delay":
                    book.time = 3601
                    book.restart()
                elif event in ("due", "duplicates", "recover", "settle"):
                    for _ in range(2 if event == "duplicates" else 1):
                        action = "COMMIT" if event == "settle" else "PREPARE"
                        if any(r[1] == "use" for r in journal.history()):
                            clear(action)
                            if event == "duplicates":
                                with self.assertRaisesRegex(ValueError, "already claimed"):
                                    clear("PREPARE", "alias")
                        else:
                            with self.assertRaises(ValueError):
                                clear(action)
                        audit()
                if not queued and {"queue", "withdraw"} <= set(seen):
                    revision = journal.stage("paper", "v2")
                    journal.decide("correct", revision, key)
                    response = journal.stage("response", "v2", depends=[revision])
                    journal.decide("queue", response, key)
                    queued = True
                audit()
        finally:
            book.conn.close()

    def test_all_orders(self):
        for order in orders("admit use due withdraw queue duplicates delay"):
            with self.subTest(order=order), databases() as root:
                self.history(root, order)


def strict_owner(r, index):
    # Model business rows. The SDK checks standing and reads the actual effects.
    ref = r.p.owners[index]
    path = r.path / (ref.issuer + ".db")
    with closing(sqlite3.connect(path)) as db:
        db.executescript("""
            CREATE TABLE authority(state TEXT);
            INSERT INTO authority VALUES ('OPEN');
            CREATE TABLE effects(cid,slot,kind,asset,amount,refund);
        """)

    def standing(db, p, kind):
        state = db.execute("SELECT state FROM authority").fetchone()[0]
        if kind == "REVERSE" or state == "OPEN":
            return "PRESERVED"
        return "DEFEATED" if state == "CLOSED" else "UNRESOLVED"

    def write(db, p, kind, refund):
        db.execute("INSERT INTO effects VALUES(?,?,?,?,?,?)",
                   (p.cid, ref.key, kind, p.asset, p.intent.amount, refund))
        return True

    def read(db, p, owner):
        row = db.execute("SELECT * FROM effects ORDER BY rowid DESC").fetchone()
        return cm.LocalEffect(*row) if row else cm.LOCAL_ABSENT

    return cm.OwnerJournal(path, ref, r.sign(ref.issuer), r.verify, lambda o: o.epoch == r.current,
                           apply=write, read_effect=read, read_standing=standing)


class ScenarioB(unittest.TestCase):
    # Lease and network buffers are models. Cancellation reaches the three
    # owners separately. The payment reply stays off the broker until lookup.
    def history(self, root, order):
        r = Rig(root)
        inventory, payment = (strict_owner(r, i) for i in (1, 2))
        seen = []
        command = None
        reserved = False
        lost = []
        agents = [("B", r.b), ("C", r.broker())]
        if order.index("loss") < order.index("capture"):
            agents.reverse()

        def before(a, b):
            return a in seen and (b not in seen or seen.index(a) < seen.index(b))

        def audit():
            authorized = before("authorize", "cancel")
            leased = authorized and before("authorize", "lease") and before("lease", "cancel")
            captured = leased and before("lease", "capture") and before("capture", "cancel")
            allocated = captured and before("capture", "change")
            self.assertEqual(bool(command), leased)
            self.assertEqual(rows(inventory.path, "SELECT state FROM authority"),
                             [("CLOSED" if "change" in seen else "OPEN",)])
            for owner, did in [(inventory, allocated), (payment, captured)]:
                self.assertEqual(rows(owner.path, "SELECT kind,amount FROM effects"),
                                 [("EXECUTE", 8)] if did else [])
            self.assertEqual(r.b.remaining, 2 if authorized else 10)
            if authorized:
                s = r.b.status("A", tick)
                self.assertEqual(s["exposure"], 8)
                self.assertEqual(s["outcomes"][2]["observed"], "UNKNOWN")
                self.assertEqual(s["status"], "CLOSING" if "cancel" in seen
                                 else "UNKNOWN" if leased else "RESERVED")
            self.assertEqual(rows(r.b.path, "SELECT op FROM purchases"), [("A",)] if authorized else [])
            self.assertFalse(rows(r.b.path, "SELECT * FROM adjustments"))

        for tick, event in enumerate(order, 1):
            seen.append(event)
            if event == "authorize" and "cancel" not in seen:
                r.b.reserve(r.p, "need", r.auth, tick, review_at=120)
                reserved = True
            elif event == "lease" and reserved:
                if "cancel" in seen:
                    with self.assertRaises(cm.Refused):
                        r.b.execute("A", r.auth, tick)
                else:
                    command = r.b.execute("A", r.auth, tick)
            elif event == "change":
                with closing(sqlite3.connect(inventory.path)) as db, db:
                    db.execute("UPDATE authority SET state='CLOSED'")
            elif event == "capture" and command:
                if "change" in seen and "cancel" not in seen:
                    with self.assertRaisesRegex(cm.Refused, "DEFEATED"):
                        inventory.process(r.p, command, tick)
                else:
                    item = inventory.process(r.p, command, tick)
                    r.b.receive("A", item)
                lost.append(payment.process(r.p, command, tick))
            elif event == "cancel" and reserved:
                close = r.close()
                r.send(0, close, tick)
                r.b.receive("A", inventory.process(r.p, close, tick))
                lost.append(payment.process(r.p, close, tick))
                with self.assertRaises(cm.Refused):
                    r.b.execute("A", r.auth, tick, retry=bool(command))
            elif event == "loss":
                lost.clear()
                r.b = r.broker()
            elif event == "replace":
                for op, agent in agents:
                    with self.assertRaises(cm.Refused):
                        r.replace(agent, op, price=0)
                    audit()
            audit()

        if not reserved:
            return
        captured = bool(rows(payment.path, "SELECT * FROM effects"))
        allocated = bool(rows(inventory.path, "SELECT * FROM effects"))
        reply = payment.status(r.p, 7)
        self.assertEqual(reply["receipt"]["disposition"], "EFFECT_FINAL" if captured else "FENCED_UNUSED")
        r.b.receive("A", reply)
        self.assertEqual(r.b.remaining, 2 if captured else 10)
        if captured:
            with self.assertRaises(cm.Refused):
                r.replace(price=0)
            remedy = r.close(refund=6)
            if allocated:
                r.b.receive("A", inventory.process(r.p, remedy, 8))
                self.assertEqual(r.b.remaining, 2)
            r.b.receive("A", payment.process(r.p, remedy, 8))
        retained = 2 if captured else 0
        for delayed in [reply, *lost]:
            r.b.receive("A", delayed)
            self.assertEqual(r.b.remaining, 10 - retained)
            self.assertEqual(r.b.status("A", 9)["status"], "RELEASED")
        self.assertEqual(rows(r.b.path, "SELECT charged,returned FROM adjustments"),
                         [(retained, 8 - retained)])
        self.assertEqual(rows(payment.path, "SELECT kind,refund FROM effects ORDER BY rowid"),
                         [("EXECUTE", 0), ("REVERSE", 6)] if captured else [])
        self.assertEqual(rows(inventory.path, "SELECT kind FROM effects ORDER BY rowid"),
                         [("EXECUTE",), ("REVERSE",)] if allocated else [])
        with self.assertRaisesRegex(cm.Refused, "remaining need"):
            r.b.reserve(stay("B", 7), "need", r.auth, 9, predecessor="A", generation=1,
                        review_at=120, remaining_need=lambda *_: False)
        winner, broker = agents[0]
        self.assertEqual(broker.reserve(stay(winner, 7), "need", r.auth, 10, predecessor="A",
                                        generation=1, review_at=120, remaining_need=allowed), "RESERVED")
        with self.assertRaises(cm.Refused):
            r.replace(agents[1][1], agents[1][0], price=0)
        self.assertEqual(r.b.remaining, 3 - retained)
        with self.assertRaises(cm.Refused):
            broker.execute(winner, r.auth, 11, remaining_need=lambda *_: False)
        self.assertEqual(broker.execute(winner, r.auth, 12, remaining_need=allowed)["kind"], "EXECUTE")
        self.assertEqual(r.b.remaining, 3 - retained)

    def test_all_orders(self):
        for order in orders("authorize lease change capture cancel loss replace"):
            with self.subTest(order=order), databases() as root:
                self.history(root, order)


def panel(roster=None):
    # Model a previously verified roster, draw and commitment openings.
    if roster is None:
        roster = tuple(rv.Candidate(str(i), f"op{i}", f"model{i}", f"pipe{i}", True, False)
                       for i in range(7))
    draw = rv.Draw("case-A", 1, "cut-1", "rule-1", "random-1", roster, True, True)
    review = rv.Review(draw.case, draw.policy)
    selected = review.freeze(draw)
    votes = [rv.Vote(draw, c.seat, "SUPPORTED", True, True) for c in roster]
    return review, draw, selected, votes


class ScenarioC(unittest.TestCase):
    def test_same_report_opposite_business_evidence(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            r = Rig(root)
            cmd = r.start()
            r.path = root / "posted"
            r.path.mkdir()
            payment = strict_owner(r, 2)
            r.path = root
            # Model a faulty issuer that signs a decision without making the payment.
            # Same key, plan and time in the other history, with a real posting.
            blind = cm.OwnerJournal(root / "blind", r.p.owners[2], r.sign("payment"),
                                    r.verify, lambda _: True)
            claim = blind.process(r.p, cmd, 4)
            self.assertEqual(payment.process(r.p, cmd, 4), claim)
            self.assertEqual(rows(payment.path, "SELECT kind FROM effects"), [("EXECUTE",)])
            body = cm.validate(claim, r.p, r.p.owners[2], r.verify)
            self.assertEqual(body["disposition"], "EFFECT_FINAL")
            scope = (r.p.cid, "release deposit", "cut-1")
            policy = {"issuer": ("EFFECT_FINAL", 5), "bank": ("POSTED", 5),
                      "eligibility": ("ALLOWED", 5)}
            evidence = [unc.Evidence("issuer", body["disposition"], scope, 4, True)]
            release = []

            def check(blockers):
                denied = unc.gate(policy, scope, evidence, 5)
                if not denied:
                    release.append(r.p.cid)
                self.assertEqual(denied, blockers)
                self.assertFalse(release)
                s = r.b.status("A", 5)
                self.assertEqual((s["exposure"], s["remaining"]), (8, 2))
                with self.assertRaises(cm.Refused):
                    r.replace(price=0)

            r.b.receive("A", claim)
            check({"bank": ["MISSING"], "eligibility": ["MISSING"]})
            # Independent bank evidence is stipulated for this cut. No witness
            # can reconstruct the eligibility check from these observations.
            evidence.append(unc.Evidence("bank", "DECLINED", scope, 4, True))
            missing = {"bank": ["UNSATISFIED"], "eligibility": ["MISSING"]}
            check(missing)
            review, draw, _, votes = panel()
            for n in range(8):
                answer = review.tally(draw, votes[:n], closed=n == 7,
                                      admissible=True, coverage=False)
                self.assertEqual(answer, "INCONCLUSIVE")
                check(missing)
            # A second authenticated owner history contradicts the claim.
            close = r.close()
            for i in (0, 1, 2):
                r.send(i, close)
                check(missing)
            self.assertEqual(r.b.status("A", 6)["status"], "REVIEW")
            self.assertEqual(len(rows(r.b.path,
                "SELECT record_id FROM observations WHERE slot='A-PAYMENT'")), 2)
            self.assertEqual(r.b.receive("A", claim), "REVIEW")
            check(missing)
            self.assertFalse(rows(r.b.path, "SELECT * FROM adjustments"))


class ScenarioD(unittest.TestCase):
    def test_same_votes_different_origins(self):
        _, baseline, _, _ = panel()
        for attribute in ("operator", "pipeline", "model_family"):
            # Four independent candidates and three aliases. Include reserves
            # to show that a valid panel can still lack independent evidence.
            for reserves in (0, 3):
                ranked = tuple(replace(c, **{attribute: "one"}) if i < 3 else c
                               for i, c in enumerate(baseline.ranked))
                ranked += tuple(rv.Candidate(f"r{i}", f"o{i}", f"m{i}", f"p{i}", True, False)
                                for i in range(reserves))
                review, draw, seats, votes = panel(ranked)
                self.assertEqual(len(seats), 7 if reserves else 0)
                count = sum(getattr(c, attribute) == "one" for c in seats)
                self.assertLessEqual(count, 1 if attribute == "operator" else 2)
                for n in range(len(votes)+1):
                    result = review.tally(draw, votes[:n], closed=n == len(votes),
                                          admissible=True, coverage=False)
                    self.assertEqual(result, "INCONCLUSIVE")
                if not reserves:
                    self.assertEqual(review.tally(draw, votes, closed=True, admissible=True,
                                                  coverage=True), "INCONCLUSIVE")

        # The agreed rule also requires two independent observations of a fact.
        # Model control evidence for the sources separately from seat ownership.
        for sources in (["lab"] * 7, ["lab", None] * 3 + ["lab"], ["lab", "other"] * 3 + ["lab"]):
            review, draw, seats, votes = panel()
            self.assertEqual(len(seats), 7)
            for n in range(1, 8):
                origins = set(sources[:n]) - {None}
                result = review.tally(draw, votes[:n], closed=n == 7, admissible=True,
                                      coverage=len(origins) >= 2)
                supported = n == 7 and "other" in sources
                self.assertEqual(result, "FINDING_SUPPORTED" if supported else "INCONCLUSIVE")


class ScenarioE(unittest.TestCase):
    def test_two_local_views_one_contested_right(self):
        # Model disjoint grants for local work and a single REC owner with
        # a separately recovered generation. Neither community can mint it.
        with TemporaryDirectory() as folder:
            root = Path(folder)
            key = object()
            sites = {k: StateJournal(root / k, k, key) for k in ("east", "west")}
            old, receipts, cuts = {}, {}, {}
            book = rec.Book("invoice", 10, "lab", "shares", {})
            stale = deepcopy(book)

            def balance(free, pending, paid):
                book.check()
                self.assertEqual(book.free, free)
                self.assertEqual(sum(v[1] for v in book.in_flight.values()), pending)
                self.assertEqual(book.paid, paid)
                self.assertEqual(sum(free.values()) + pending + sum(paid.values()), 10)
                for site, cut in cuts.items():
                    self.assertEqual(sites[site].history()[:len(cut)], cut)

            for name, j in sites.items():
                old[name] = j.stage("paper", "v1")
                j.decide("admit", old[name], key)
                j.advance(root / (name + ".cache"), 1)
                cuts[name] = j.history()
                balance({"lab": 10}, 0, {})
            rec.act(book, "prior", "reserve", ["lab", 6, "CLEAR"])
            balance({"lab": 4}, 6, {})
            east, west = sites.values()
            east.decide("withdraw", old["east"], key, retract=True)
            self.assertIsNone(east.read("paper"))
            self.assertEqual(west.read("paper"), "v1")
            self.assertEqual(east.projected(root / "east.cache", "paper"), ("UNCERTAIN", None))
            balance({"lab": 4}, 6, {})
            revision = east.stage("paper", "v2")
            east.decide("correct", revision, key)
            for name, j in sites.items():
                local = dict(time=3650, expires=4000, accepted=True, mandate=True,
                             known=True, fresh_required=False, fresh=False)
                self.assertEqual(rec.evaluate(**local), "ALLOW")
                self.assertEqual(rec.evaluate(**dict(local, expires=90, fresh_required=True)),
                                 "INDETERMINATE")
                head, version = j.read_head("paper")
                self.assertEqual(version, "v2" if name == "east" else "v1")
                observation = j.stage("analysis", [name, version], depends=[head])
                j.decide("local-use", observation, key)
                receipts[name] = j.read("analysis")
                self.assertEqual(receipts[name], [name, version])
                balance({"lab": 4}, 6, {})
                cuts[name] = j.history()
                with self.assertRaisesRegex(rec.Refusal, "no exact disposition"):
                    rec.act(book, name, "remap", [name, "lab", name, 4])
                balance({"lab": 4}, 6, {})

            rec.act(book, "delay", "resolve", ["prior", "CLEAR", "TIMEOUT"])
            balance({"lab": 4}, 6, {})
            # Connectivity and evidence return. Receipt of a record gives no
            # automatic local recognition. West later recognizes the withdrawal.
            for name, j in sites.items():
                peer = "west" if name == "east" else "east"
                j.stage("incoming", receipts[peer])
                self.assertEqual(j.read("analysis"), receipts[name])
                self.assertIsNone(j.read_head("incoming"))
                balance({"lab": 4}, 6, {})
            self.assertEqual(rec.evaluate(**dict(local, fresh=True, effective_revocation=True)), "DENY")
            west.decide("notice", old["west"], key, retract=True)
            self.assertIsNone(west.read("analysis"))
            self.assertEqual(east.read("analysis"), ["east", "v2"])
            with self.assertRaises(StaleRevision):
                west.stage("reuse", "quote", depends=[old["west"]])
            for i in range(2, len(west.history())+1):
                west.advance(root / "west.cache", i)
            self.assertEqual(west.projected(root / "west.cache", "paper"), ("ABSENT", None))
            balance({"lab": 4}, 6, {})
            with self.assertRaisesRegex(rec.Refusal, "writer fenced"):
                stale.apply("copy", "reserve", ["lab", 10, "DIRECT"],
                            expected=0, witness=book.generation)
            balance({"lab": 4}, 6, {})
            book.authorized["award"] = ("invoice", "lab", "west", 4, "shares")
            rec.act(book, "move", "remap", ["award", "lab", "west", 4])
            balance({"lab": 0, "west": 4}, 6, {})
            for op in ("recover", "echo"):
                rec.act(book, op, "resolve", ["prior", "CLEAR", "FINAL"])
                balance({"lab": 0, "west": 4}, 0, {"lab": 6})
            with self.assertRaises(rec.Refusal):
                rec.act(book, "again", "remap", ["award", "lab", "west", 4])
            balance({"lab": 0, "west": 4}, 0, {"lab": 6})


class ScenarioF(unittest.TestCase):
    def test_recover_without_broadening_access(self):
        # The proprietary front end goes offline. The holder still has access
        # to the authoritative journals. This models the independent lease.
        with TemporaryDirectory() as folder, ExitStack() as stack:
            root = Path(folder)
            book = Book(root / "funds")
            stack.callback(lambda: book.conn.close())
            r = Rig(root)
            p = unc.contract(unc.EXAMPLE.read_text())
            p.update(operation=r.p.op, terms=r.p.intent.terms_cid, scope=r.p.cid)
            source = p["choice"]["primary"]
            target = p["choice"]["standby"][0]
            book.sign = lambda body, purpose: r.sign("order")(canonical_bytes(dict(body, purpose=purpose)))
            ledger = Ledger(book)
            with book.tx() as db:
                book.v.open_hold(db, "escrow", SPEC_POOL, "seller", 8)
                private = ledger.append(db, "DISPUTE", {"case": r.p.cid, "note": "sensitive"}, public=False)
            public = ledger.receipt(private["receipt_id"])
            with book.tx() as db:
                self.assertEqual(book.v.clear_status(db, "escrow"), None)
            r.start()
            key = bytes(32)
            stale = r.b.export(key)
            close = r.close()
            r.send(0, close)
            bundle = r.b.export(key)
            record = root / "permitted.json"
            record.write_bytes(canonical_bytes(dict(terms=p, reference=public, missing=["inventory", "payment"])))
            scope = (r.p.cid, "r1", "seat", "review", "payment-fenced", "cut", "predicate-v1")
            grant = rv.Grant(scope, 1, 10, True, True)

            def audit(client):
                state = client.status("A", 121)
                self.assertEqual((state["exposure"], state["remaining"], state["next_action"]),
                                 (8, 2, "REVIEW"))
                self.assertEqual(state["missing"], ["A-INVENTORY", "A-PAYMENT"])
                self.assertEqual(book.check()["hold:escrow"], 8)
                self.assertEqual(book.conn.execute("SELECT status FROM vouch_holds").fetchone()[0], "OPEN")
                self.assertNotIn(b"sensitive", record.read_bytes())
                self.assertNotIn(private["salt"].encode(), record.read_bytes())
                with self.assertRaises(cm.Refused):
                    r.replace(client, price=0)

            audit(r.b)
            r.writer = False
            book.restart()
            audit(r.b)
            with self.assertRaises(cm.Refused):
                r.close()
            # The new reader checks inclusion and the fixture signature.
            # Ed25519 here models ledger key policy. No native 128f claim.
            data = json.loads(record.read_bytes())
            terms = unc.contract(json.dumps(data["terms"]))
            self.assertEqual(unc.binding(terms), unc.binding(p))
            receipt = data["reference"]
            self.assertEqual(receipt["block_hash"], private["block_hash"])
            self.assertTrue(verify_inclusion(receipt["receipt_id"], receipt["proof"],
                                             receipt["block"]["omniroot"]))
            fields = ("height", "timestamp", "kind", "payload_digest", "previous_hash",
                      "public", "receipt_id", "block_hash")
            body = {field: receipt[field] for field in fields}
            self.assertTrue(r.verify("order", canonical_bytes(dict(body, purpose="RECEIPT_MINT")),
                                     receipt["signature"]))
            incoming = r.broker()
            with self.assertRaises(cm.Refused):
                incoming.resume(bundle, key)
            audit(incoming)
            event = unc.Handoff(unc.binding(terms), source, target, 4, True, True, False, False, True, False)
            for transfer in (event, replace(event, old_writer_fenced=True, open_effects_resolved=True),
                             replace(event, semantics_match=True, old_writer_fenced=True)):
                self.assertEqual(unc.handoff(terms, transfer, source, 4, unforeseen=False), "OBSERVE_ONLY")
                audit(incoming)
            options = dict(verified_result="INCONCLUSIVE", method_approved=True, budget_reserved=True)
            for changed in (replace(grant, current=False), replace(grant, scope=scope[:2]+(target,)+scope[3:])):
                with self.assertRaises(ValueError):
                    rv.reviewer_view(changed, scope, 5, **options)
                audit(incoming)
            with self.assertRaises(ValueError):
                rv.reviewer_view(grant, scope, 5, **dict(options, method_approved=False))
            self.assertEqual(rv.reviewer_view(grant, scope, 5, **options),
                             {"question": "payment-fenced", "answer": "INCONCLUSIVE"})
            audit(incoming)
            # Only a compatible recovery client gets the single writer lease.
            # Journal recovery alone does not authorize provider substitution.
            recovery = cm.ClosureBroker(r.b.path, r.auth, r.sign("guest"), r.verify, lambda: True)
            with self.assertRaises(cm.Refused):
                recovery.resume(stale, key)
            with self.assertRaises(cm.Refused):
                recovery.close("A", "repair", allowed)
            audit(recovery)
            recovery.resume(bundle, key)
            self.assertEqual(recovery.close("A", close["command_id"], allowed), close)
            audit(recovery)
            with self.assertRaises(cm.Refused):
                r.close()
            audit(recovery)


class ScenarioG(unittest.TestCase):
    def test_protected_care_and_separate_emergency_funding(self):
        # Model the care agreement with the example loss limits. The recipient
        # confirmed delivery. Eligibility for reimbursement remains disputed.
        with TemporaryDirectory() as folder, ExitStack() as stack:
            root = Path(folder)
            book = Book(root / "care")
            stack.callback(book.conn.close)
            p = unc.contract(unc.EXAMPLE.read_text())
            p.update(operation="meal", scope="care/meal", loss_group="care/meal/claim",
                     asset=SHARE_ASSET)
            case = unc.LossBook(p, 4)
            key = object()
            j = StateJournal(root / "care-log", "recipient", key)
            grant = j.stage("service", "authorized")
            j.decide("authorize", grant, key)
            with book.tx() as db:
                book.v.open_hold(db, "past", SPEC_POOL, "provider", 10)
                book.v.transfer(db, SPEC_POOL, "urgent-fund", 2, "fund")
            delivered = j.stage("delivery", "received", depends=[grant])
            j.decide("confirm", delivered, key)
            terms = unc.binding(p)
            required = {"eligibility": ("YES", 20), "provider": ("CONFIRMED", 20)}
            facts = [unc.Evidence("eligibility", x, terms, 100, True) for x in ("YES", "NO")]
            facts.append(unc.Evidence("provider", "CONFIRMED", terms, 100, True))
            helped = False

            def audit(held, cost, pending, received):
                self.assertEqual(j.read("delivery"), "received")
                self.assertEqual(j.read("service"), "authorized")
                self.assertEqual((case.held, case.review_cost), (held, cost))
                pos = case.position()
                self.assertEqual((pos["pending"], pos["received"]), (pending, received))
                self.assertLessEqual(pending + received, 10)
                self.assertEqual(pos["available"], min(6, 10 - received) - pending if received <= 4 else 0)
                blockers = unc.gate(required, terms, facts, case.clock)
                self.assertIn("CONFLICT", blockers["eligibility"])
                self.assertEqual("provider" in blockers, len(facts) == 2)
                units = book.check()
                self.assertEqual(units["hold:past"], 10)
                self.assertEqual((units["urgent-fund"], units["clinic"]), (0, 2) if helped else (2, 0))

            def post(event, action, ref, units, tick, **options):
                return case.apply(event, action, ref, units, tick=tick, epoch=4,
                                  group=p["loss_group"], **(dict(approved=True) | options))

            audit(0, 0, 0, 0)
            post("review", "review", "claim", 3, 101, party="guest")
            audit(0, 3, 0, 0)
            post("hold", "hold", "claim", 4, 102)
            audit(4, 3, 0, 0)
            facts.pop()
            audit(4, 3, 0, 0)
            with self.assertRaises(ValueError):
                post("retry", "review", "new-forum", 1, 103, party="guest")
            audit(4, 3, 0, 0)
            # A new service has its own recipient consent and independent budget.
            urgent = ("care/urgent", "clinic")
            for decision in (None, False, True, True):
                records = [unc.Evidence("care", "ALLOW", urgent, 104, decision)]
                if not unc.gate({"care": ("ALLOW", 1)}, urgent, records, 104):
                    with book.tx() as db:
                        book.v.transfer(db, "urgent-fund", "clinic", 2, "urgent")
                helped = decision is True
                audit(4, 3, 0, 0)
            post("reserve", "reserve", "insurer", 6, 105)
            audit(4, 3, 6, 0)
            post("refund", "credit", "rail", 4, 106)
            audit(4, 3, 6, 4)
            self.assertEqual(post("refund", "credit", "rail", 4, 107), "REPLAY")
            audit(4, 3, 6, 4)
            with self.assertRaises(ValueError):
                post("extra", "reserve", "other", 1, 108)
            audit(4, 3, 6, 4)
            with self.assertRaises(ValueError):
                post("renew", "hold", "alias", 1, 110)
            audit(0, 3, 6, 4)
            post("challenge", "appeal", "appeal", 2, 111, party="guest")
            audit(0, 5, 6, 4)
            with self.assertRaises(ValueError):
                post("again", "appeal", "new-key", 1, 112, party="guest")
            audit(0, 5, 6, 4)
            post("pay", "paid", "insurer", 6, 113)
            audit(0, 5, 0, 10)
            self.assertEqual(post("pay", "paid", "insurer", 6, 114), "REPLAY")
            audit(0, 5, 0, 10)
            with self.assertRaises(ValueError):
                post("duplicate", "reserve", "alias", 1, 115)
            audit(0, 5, 0, 10)


if __name__ == "__main__":
    if Path(cm.__file__).resolve() != sdk / "wwaa_core/commerce.py":
        raise RuntimeError("wrong SDK")
    unittest.main(argv=[sys.argv[0], "-v", *tests], failfast=True)
