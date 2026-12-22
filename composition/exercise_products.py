"""Executable SDK observations for selected prefixes of journeys.json.

All authorities, identities, clocks, grants and postings are disposable. Nothing
is sent to a provider. An unobserved transition is never filled from a vector.
"""

import argparse
import json
import sqlite3
from contextlib import closing, contextmanager
from dataclasses import replace
from itertools import combinations, permutations
from pathlib import Path
from tempfile import TemporaryDirectory

from wwaa_core import crypto
from wwaa_core.active_state import WorkerLease
from wwaa_core.broker import Broker, Intent
from wwaa_core.canonical import b64, canonical_bytes, digest, unb64
from wwaa_core.commerce import (
    ClosureBroker,
    Coverage,
    Owner,
    OwnerJournal,
    Purchase,
    Refused,
)
from wwaa_core.ledger import Ledger, verify_receipt
from wwaa_core.mandate import Mandate, check_rights
from wwaa_core.spec_network import check_commitments, commitment, make_commit
from wwaa_core.spine import Spine
from wwaa_core.spine_journal import StaleRevision, StateJournal
from wwaa_core.vouch import (
    AUDIT_POOL,
    Q64,
    RIGHTS_POOL,
    SPEC_POOL,
    SUPPLY,
    Vouch,
    advance_index,
    live_value,
)

if not __debug__:
    raise RuntimeError("Run without Python optimization so evidence assertions are enabled")


@contextmanager
def refuses(error):
    try:
        yield
    except error:
        return
    raise AssertionError(f"expected {error.__name__}")


class Key:
    """Ephemeral SDK key for one fixture identity. Never persisted."""

    def __init__(self):
        self.public, self._secret = crypto.generate_keypair("128f")

    def sign(self, suite, body):
        return crypto.sign(suite, self._secret, body)

    def encode(self, body):
        return b64(self.sign("128f", body))

    def accepts(self, body, signature):
        return crypto.verify("128f", self.public, body, unb64(signature, 17088))


class Run:
    """Storage, clock and observation harness for one independent case."""

    def __init__(self, root, vector):
        self.path = root / "authority.sqlite"
        self.conn = sqlite3.connect(self.path, isolation_level=None)
        self.conn.row_factory = sqlite3.Row
        self.genesis = {"t0": 0}
        self.time = 0
        self.node, self.writer = Key(), Key()
        self.money, self.ledger = Vouch(self), Ledger(self)
        self.key = object()
        self.state = StateJournal(root / "spine", "exercise", self.key)
        self.cache = root / "projection"
        self.vector = vector
        self.events = []
        self.prefix = -1

    def now(self):
        return self.time

    @contextmanager
    def tx(self):
        self.conn.execute("BEGIN IMMEDIATE")
        with self.conn:
            yield self.conn

    def sign(self, payload, purpose):
        return self.node.encode(canonical_bytes(dict(payload, purpose=purpose)))

    def receipt(self, kind, payload, *, public=True):
        with self.tx() as db:
            item = self.ledger.append(db, kind, payload, public=public)
        wire = self.ledger.receipt(item["receipt_id"])
        assert verify_receipt(wire, self.node.public)
        return wire

    def settle(self, name, **kwargs):
        with self.tx() as db:
            return self.money.settle(db, name, **kwargs)

    def open(self, name, recipient, amount, payer=SPEC_POOL, end=None):
        with self.tx() as db:
            return self.money.open_hold(db, name, payer, recipient, amount, end)

    def units(self, account):
        return self.money.balance(account)["micro_knc"]

    def promote(self, name, value, *parents, serial="1"):
        rev = self.state.stage(name, value, depends=parents)
        self.state.decide(name + serial, rev, self.key)
        return rev

    def observe(self, event, method, **measured):
        """Use vector values only as expected outputs at the named prefix."""
        expected = self.vector["initial"].copy()
        for i, (name, updates) in enumerate(self.vector["steps"]):
            expected.update(updates)
            if name == event:
                break
        else:
            raise AssertionError(("unknown event", event))
        assert i > self.prefix and measured, event
        for field, result in measured.items():
            assert type(result) is type(expected[field]) and result == expected[field], (
                event,
                field,
                result,
                expected[field],
            )
        self.prefix = i
        self.events.append(
            {
                "event": event,
                "checked": measured,
                "evidence": method,
                "unmeasured_changes": sorted(set(updates) - set(measured)),
            }
        )
        # Independently inspect the postings at each observed prefix.
        assert self.conn.execute("SELECT SUM(shares) FROM vouch_accounts").fetchone()[0] == SUPPLY
        assert not self.conn.execute(
            "SELECT op_id FROM vouch_postings GROUP BY op_id HAVING SUM(delta_shares)<>0"
        ).fetchone()

    def report(self):
        done = {item["event"] for item in self.events}
        return {
            "scope": "selected SDK component observations and local analogues only, see PRODUCTS.md",
            "observations": self.events,
            "unobserved_events": [name for name, _ in self.vector["steps"] if name not in done],
        }


def migration(r, operations, holds, receipts, budget):
    terms = {"version": 1, "scope": "fixture"}
    lease = WorkerLease(
        "job", "first", terms, budget=budget, grants=["local-use"], recovery_ref="fixture"
    )
    lease.record("first", 0, operations, holds, receipts)
    bundle = lease.export("first", 0, "second", r.writer)
    cid = digest("WWAA-TERMS-v5.3", terms)
    target = lease.migrate(bundle, "second", r.writer.public, supported_terms_cid=cid)
    assert target["operations"] == operations and target["holds"] == holds
    assert target["receipts"] == receipts and target["owner"] == "second"
    with refuses(ValueError):
        lease.migrate(bundle, "second", r.writer.public, supported_terms_cid=cid)
    return lease, target


def grant(*dependencies, right="USE"):
    return {"dependencies": list(dependencies), "rights": [right], "complete": True, "fresh": True}


def compute(rev):
    task = {
        "candidates": [{"procedure_id": rev, "score": 4, "answer": "advisory", "cited_pages": [93]}]
    }
    lease = {
        "task": task,
        "task_cid": digest("WWAA-CITATION-TASK-v5.3", task),
        "lease_id": "lease",
        "job_id": "job",
        "worker": "worker",
        "slot": 0,
        "commitments": [],
    }
    sealed, opening = make_commit(lease)
    assert commitment(lease, opening["result"], opening["salt"]) == sealed["commitment"]
    assert opening["result"]["procedure_ids"] == [rev]
    with refuses(ValueError):
        check_commitments(
            lease, sealed, {"commitments": [{"slot": 0, "commitment": sealed["commitment"]}]}
        )
    # Eight locally generated assignments. No quorum or network is inferred.
    all_slots = [{"slot": 0, "commitment": sealed["commitment"]}]
    for slot in range(1, 8):
        other = dict(lease, worker=f"worker-{slot}", slot=slot, lease_id=f"lease-{slot}")
        other_commit, _ = make_commit(other)
        all_slots.append({"slot": slot, "commitment": other_commit["commitment"]})
    check_commitments(lease, sealed, {"commitments": all_slots})
    return opening["result"]["claim_cid"]


def plan(amount, quote, *, deadline=100):
    owners = tuple(Owner(role, role, role + "-A") for role in ("ORDER", "INVENTORY", "PAYMENT"))
    return Purchase(
        "buyer",
        Intent("A", "buy", "seller", amount, "terms", quote),
        quote,
        owners,
        deadline,
        deadline,
    )


class PurchaseCase:
    def __init__(self, r, purchase):
        self.r, self.p = r, purchase
        self.auth = Mandate(
            "buyer",
            "agent",
            {"buy"},
            {"seller", "alternative"},
            set(),
            purchase.intent.amount,
            purchase.accept_until,
        )
        self.keys = {name: Key() for name in ["buyer", *(o.issuer for o in purchase.owners)]}
        self.epoch = 1

    def verify(self, name, body, signature):
        return name in self.keys and self.keys[name].accepts(body, signature)

    def client(self, epoch, **kw):
        return ClosureBroker(
            self.r.path.parent / "broker",
            self.auth,
            self.keys["buyer"].encode,
            self.verify,
            lambda: self.epoch == epoch,
            **kw,
        )

    def payment(self, cmd, apply=None):
        owner = self.p.owners[2]
        journal = OwnerJournal(
            self.r.path,
            owner,
            self.keys[owner.issuer].encode,
            self.verify,
            lambda x: x == owner,
            apply,
        )
        return journal.process(self.p, cmd, 2)


def table(r):
    auth = Mandate("reader", "agent", {"read"}, {"advisor"}, {"search"}, 1, 10, rights={"USE"})
    advisory = Broker(auth)
    query = Intent("lookup", "read", "advisor", 0, "terms", "walnut", ("search",))
    assert advisory.decide(query, auth, 0) == "ALLOW"
    r.observe("discover", "local search scope check", scope=query.data_scope[0])
    incoming = Spine(r.key, object())
    episode = incoming.ingest("fixture", {"table": "walnut"})
    assert not episode.believed and incoming.read("inspection") is None
    r.observe(
        "inspect",
        "quarantined SPINE episode",
        evidence="observed" if not episode.believed else "approved",
    )
    rev = r.promote("inspection", {"source": episode.revision, "table": episode.payload["table"]})
    graph = {rev: grant()}
    use = Intent("advice", "read", "advisor", 1, "terms", rev, ("search",), ("USE",), rev)
    assert advisory.decide(replace(use, data_scope=("CAD",)), auth, 1, graph) == "DENY"
    assert advisory.reserve(use, auth, 1, graph) == "ALLOW"
    r.observe(
        "use advisory seat",
        "rights-scoped one-unit Broker reservation",
        seats=advisory.remaining,
        cad=advisory.decide(replace(use, data_scope=("CAD",), amount=0), auth, 1, graph) == "ALLOW",
    )
    assert advisory.reserve(use, auth, 1, graph) == "reserved"
    r.observe("replay advisory", "same operation, one debit", seats=advisory.remaining)
    claim = compute(rev)
    r.open(claim, "worker", 100)
    deltas = r.settle(claim, tariff="compute", recipients=["worker"])["deltas"]
    r.observe(
        "separate compute",
        "commitment opening and VOUCH compute tariff",
        compute=[deltas[k] for k in ("worker", RIGHTS_POOL, AUDIT_POOL)],
    )
    p = plan(100, "table-v1")
    p = replace(
        p, intent=replace(p.intent, payload_cid=claim, source_revision=rev, rights=("USE",))
    )
    case = PurchaseCase(r, p)
    case.auth = replace(case.auth, rights={"USE"})
    broker = case.client(1)
    broker.reserve(p, "table", case.auth, 0, review_at=120, grants=graph)
    cmd = broker.execute(p.op, case.auth, 1, grants=graph)
    r.open(p.cid, "seller", p.intent.amount)

    def apply(conn, order, kind, refund):
        assert kind == "EXECUTE" and not refund
        r.money.settle(conn, order.cid, allocations={"seller": 85, "carrier": 12, "fee": 3})

    receipt = case.payment(cmd, apply)
    duplicate = case.payment(cmd, apply)
    assert duplicate["proof"] == receipt["proof"]
    broker.receive(p.op, receipt)
    broker.receive(p.op, duplicate)
    r.observe(
        "bind quote and buy",
        "signed payment slot and atomic VOUCH allocation",
        money=broker.remaining,
        seller=r.units("seller"),
        carrier=r.units("carrier"),
        fee=r.units("fee"),
        quote=receipt["receipt"]["quote_digest"],
    )
    free = replace(
        p,
        intent=replace(p.intent, operation_id="B", provider="alternative", amount=0),
        owners=tuple(replace(o, key=o.role + "-B") for o in p.owners),
    )
    assert Broker(case.auth).decide(free.intent, case.auth, 3, graph) == "ALLOW"
    with refuses(Refused):
        broker.reserve(
            free,
            "table",
            case.auth,
            3,
            predecessor=p.op,
            generation=1,
            review_at=120,
            grants=graph,
            remaining_need=lambda *_: True,
        )
    with closing(sqlite3.connect(broker.path)) as db:
        substitute = bool(db.execute("SELECT 1 FROM purchases WHERE op='B'").fetchone())
    r.observe(
        "try substitute seller",
        "unresolved original blocks a zero-price rival",
        substitute=substitute,
    )
    r.open("carrier-lot", "cleared", 12, payer="carrier")
    r.observe("prepare CLEAR", "local VOUCH hold analogue", prepared=r.units("hold:carrier-lot"))
    with refuses(InterruptedError), r.tx() as db:
        r.money.settle(db, "carrier-lot")
        raise InterruptedError
    r.observe(
        "interrupt batch",
        "rolled back local posting",
        prepared=r.units("hold:carrier-lot"),
        settled=r.units("cleared"),
    )
    final = r.settle("carrier-lot")
    r.observe(
        "release carrier once",
        "same local lot",
        settled=r.units("cleared"),
        prepared=r.units("hold:carrier-lot"),
    )
    assert r.settle("carrier-lot") == final
    r.observe("repeat local application", "idempotent local close", settled=r.units("cleared"))


def derivative(r):
    source = r.promote("source", 1)
    approved = r.promote("approved", 1, source)
    r.observe("promote answer", "durable dependent head", approved=r.state.read("approved"))
    original = r.receipt("LICENSE_USE", {"approved": approved, "advance": 8, "earned": 2})
    r.open("advance", "author", original["payload"]["advance"])
    r.settle("advance")
    r.open("earned", "author", original["payload"]["earned"])
    r.observe(
        "license derivative",
        "signed use, posted advance and withheld royalty",
        paid=r.units("author"),
        due=r.units("hold:earned"),
    )
    queued = r.promote("queue", 1, approved)
    old = r.state.stage("dispatched", 1, depends=[queued])
    r.state.evaluate(old)
    for seq in (1, 2, 3):
        r.state.advance(r.cache, seq)
    r.observe(
        "queue workflow",
        "staged delivery depends on the actual queued revision",
        queued=r.state.read("queue"),
    )
    lease, migrated = migration(r, {}, {"earned": 2}, [original["receipt_id"]], 2)
    r.observe(
        "worker failover", "signed handoff retained earned obligation", lease=migrated["fence"] + 1
    )
    r.state.decide("withdraw", source, r.key, retract=True)
    assert set(r.state.history()[-1][-1]) == {source, approved, queued}
    assert r.state.read("approved") is None and r.state.read("source") is None
    r.observe("retract", "both heads absent, zero encodes absence", approved=0, source=0)
    with refuses(PermissionError):
        lease.record("first", 0, {}, {"earned": 2}, [])
    with refuses(StaleRevision):
        r.state.decide("dispatch-old", old, r.key)
    assert r.state.read("dispatched") is None
    r.observe(
        "old worker dispatch",
        "worker lease and durable promotion each refuse stale work",
        dispatched=0,
    )
    assert r.state.projected(r.cache, "approved") == ("UNCERTAIN", None)
    r.observe("replay old index", "cached approval cannot establish current support", dispatched=0)
    prior = r.ledger.receipt(migrated["receipts"][0])
    assert verify_receipt(prior, r.node.public) and prior["payload"]["approved"] == approved
    assert prior["payload"]["earned"] == r.units("hold:earned")
    result = r.settle("earned")
    assert result == r.settle("earned")
    r.observe(
        "late royalty",
        "verified historical receipt, single settlement",
        paid=r.units("author"),
        due=r.units("hold:earned"),
    )
    corrected = r.promote("source", 2, serial="2")
    for seq in (4, 5):
        r.state.advance(r.cache, seq)
    assert r.state.projected(r.cache, "source") == ("CURRENT", corrected)
    r.observe("correct and replay", "current contiguous projection", source=r.state.read("source"))
    live = r.promote("approved", 2, corrected, serial="2")
    r.observe("authorize new revision", "new dependency", approved=r.state.read("approved"))
    claim = compute(live)
    lease.record("second", migrated["fence"], {}, {"earned": 2}, [claim])
    r.promote("dispatched", r.state.read("approved"), live)
    r.observe(
        "dispatch corrected",
        "local verified compute and durable dispatch marker",
        dispatched=r.state.read("dispatched"),
    )


def prior_use(r, broker, op):
    snapshot = broker.snapshot()[op]
    body = {
        "operation_id": op,
        "provider": snapshot["provider"],
        "intent_cid": snapshot["intent_cid"],
        "outcome": "confirmed",
    }
    signature = r.node.encode(canonical_bytes(body))

    def deliver(evidence=body):
        def verify(issuer, data, sig):
            return issuer == snapshot["provider"] and r.node.accepts(data, sig)

        return broker.reconcile(op, evidence, signature, verify)

    return deliver


DELIVERIES = ("prior", "replay", "conflicting", "alternative")


def history(r, order):
    mandate = Mandate("branch", "agent", {"use"}, {"desk"}, set(), 1, 50)
    intent = Intent("original", "use", "desk", 1, "terms", "unit")
    broker = Broker(mandate)
    assert broker.reserve(intent, mandate, 0) == "ALLOW"
    broker.dropped_ack(intent.operation_id)
    deliver = prior_use(r, broker, intent.operation_id)
    expected = "unknown"
    for event in order:
        if event == "alternative":
            outcome = broker.reserve(replace(intent, operation_id="other"), mandate, 1)
            assert outcome == "DENY"
        elif event == "conflicting":
            # Same operation and provider, no valid signature over rejection.
            row = broker.snapshot()[intent.operation_id]
            deliver(
                {
                    "outcome": "rejected",
                    "provider": intent.provider,
                    "intent_cid": row["intent_cid"],
                    "operation_id": intent.operation_id,
                }
            )
        else:
            deliver()
            expected = "captured"
        assert (broker.status(intent.operation_id), broker.remaining) == (expected, 0)
    return expected


def exercise_permutations(r):
    count = 0
    for order in permutations(DELIVERIES):
        try:
            history(r, order)
        except AssertionError:
            # Find a shortest failing subsequence in the same relative order.
            for size in range(1, len(order) + 1):
                for subset in combinations(order, size):
                    try:
                        history(r, subset)
                    except AssertionError as failure:
                        failure.add_note("replay with --case JNY-03 --replay " + ",".join(subset))
                        raise
            raise
        count += len(order)
    return count


def cutover(r):
    auth = Mandate("branch", "agent", {"use"}, {"desk"}, set(), 1, 50)
    use = Intent("original", "use", "desk", 1, "terms", "unit")
    b = Broker(auth)
    assert b.reserve(use, auth, 0) == "ALLOW"
    b.dropped_ack(use.operation_id)
    deliver = prior_use(r, b, use.operation_id)
    r.open("grant", "used", 1)
    r.observe(
        "delegate offline",
        "unknown use and locked local VOUCH unit",
        grant=r.units("hold:grant"),
        available=b.remaining,
    )
    operations = b.snapshot()
    # An offline grant is the backing for this operation only. An unrelated
    # hold of the same amount would be a second independent obligation.
    with refuses(ValueError):
        migration(r, operations, {"grant": 1}, [], 1)
    holds = {use.operation_id: 1}
    lease, target = migration(r, operations, holds, [], 1)
    r.observe(
        "cut over",
        "verified signed snapshot with unresolved use",
        writer=target["fence"] + 1,
        grant=target["holds"][use.operation_id],
    )
    with refuses(PermissionError):
        lease.record("first", 0, operations, holds, [])
    r.observe("restore old writer", "old fence refused", available=b.remaining)
    assert deliver({"outcome": "missing"}) == "unknown"
    r.observe(
        "absence proof",
        "provider absence cannot free the original",
        available=b.remaining,
        grant=r.units("hold:grant"),
    )
    with refuses(ValueError):
        lease.record("second", 1, {}, {}, [])
    assert b.reserve(replace(use, operation_id="other"), auth, 2) == "DENY"
    r.observe(
        "new writer retry", "signed snapshot cannot drop pending duties", available=b.remaining
    )
    assert deliver() == "captured"
    lease.record("second", 1, b.snapshot(), {}, [])
    settlement = r.settle("grant")
    r.observe(
        "reconcile prior use",
        "signed provider outcome and held-unit close",
        grant=r.units("hold:grant"),
        used=r.units("used"),
        available=b.remaining,
    )
    assert deliver() == "captured" and r.settle("grant") == settlement
    prefixes = exercise_permutations(r)
    assert prefixes == 96
    r.observe(
        "duplicate redemption",
        f"same receipt and posting, {prefixes} additional Broker prefixes",
        used=r.units("used"),
        available=b.remaining,
    )


def installed(r):
    evidence = r.receipt("TEST_INSTALL", {"serial": "fixture-1"})
    initial = r.promote("installation", 1)
    r.observe(
        "record PoPE",
        "local signed fixture fact and SPINE head",
        installed=r.state.read("installation"),
    )
    r.open("earned", "licensor", 2)
    with r.tx() as db:
        r.money.transfer(db, SPEC_POOL, "bond", 10, "fund")
    auth = Mandate("user", "agent", {"demo"}, {"licensor"}, set(), 2, 50, rights={"DEMO"})
    b = Broker(auth)
    intent = Intent(
        "first",
        "demo",
        "licensor",
        1,
        "terms",
        evidence["receipt_id"],
        rights=("DEMO",),
        source_revision=initial,
    )
    rights = {initial: grant(right="DEMO")}
    assert b.reserve(intent, auth, 1, rights) == "ALLOW"
    first = r.receipt("TEST_USE", {"basis": intent.operation_id, "installation": initial})
    r.observe(
        "meter accepted use",
        "licensed operation and verified use receipt",
        basis=list(b.snapshot()),
    )
    r.observe(
        "license demonstration",
        "pinned grant check",
        access=check_rights(initial, rights, {"DEMO"}) == "ALLOW",
    )
    new = r.state.stage("installation", 2, expected=initial)
    r.state.decide("replace", new, r.key)
    rights[initial]["revoked"] = True
    r.observe(
        "replace", "corrected revision with linked prior head", active=r.state.read("installation")
    )
    assert b.reserve(replace(intent, operation_id="duplicate"), auth, 2, rights) == "DENY"
    r.observe(
        "late old utilization",
        "revoked grant cannot add a second use basis",
        basis=list(b.snapshot()),
    )
    use = r.ledger.receipt(first["receipt_id"])
    assert verify_receipt(use, r.node.public) and use["payload"]["installation"] == initial
    r.settle("earned")
    r.observe(
        "pay earned amount", "prior signed use survives replacement", paid=r.units("licensor")
    )

    def pay():
        with r.tx() as db:
            return r.money.transfer(db, "bond", "claimant", 4, "old-claim")

    result = pay()
    r.observe(
        "authorized remedy", "local posting from separately funded balance", bond=r.units("bond")
    )
    assert pay() == result and r.units("claimant") == 4
    r.observe(
        "duplicate resolution",
        "reused local posting ID",
        bond=r.units("bond"),
        paid=r.units("licensor"),
    )


def assisted(r):
    auth = Mandate("user", "desk", {"unit"}, {"provider"}, set(), 3, 3, rights={"LIMITED"})
    unit = Intent(
        "prior",
        "unit",
        "provider",
        3,
        "terms",
        "redacted",
        rights=("LIMITED",),
        source_revision="assertion",
    )
    current = {"assertion": grant(right="LIMITED")}
    b = Broker(auth)
    assert b.reserve(unit, auth, 1, current) == "ALLOW"
    b.dropped_ack("prior")
    delivered = prior_use(r, b, "prior")
    r.open("prior", "care-provider", 3)
    current["assertion"]["fresh"] = False
    decision = check_rights("assertion", current, {"LIMITED"})
    assert decision == "INDETERMINATE"
    r.observe("expire attestation", "explicit stale grant", valid=decision == "ALLOW")
    lease, target = migration(r, b.snapshot(), {"prior": 3}, [], 3)
    with refuses(PermissionError):
        lease.record("first", 0, b.snapshot(), {"prior": 3}, [])
    assert target["owner"] == "second"
    next_unit = replace(unit, operation_id="new", amount=0)
    assert b.reserve(next_unit, auth, 2, current) == "INDETERMINATE"
    assert b.reserve(next_unit, auth, 3, {"assertion": grant(right="LIMITED")}) == "DENY"
    r.observe(
        "request new automated unit",
        "stale assertion and expired mandate independently refuse free work",
        paid=r.units("care-provider"),
        remaining=r.units("hold:prior"),
    )
    assert delivered() == "captured"
    first = r.settle("prior")
    r.observe(
        "prior authorized delivery",
        "signed historic outcome and posted units",
        paid=r.units("care-provider"),
        remaining=b.remaining,
    )
    assert delivered() == "captured" and r.settle("prior") == first
    r.observe(
        "receipt replay",
        "prior op ID retained",
        paid=r.units("care-provider"),
        remaining=b.remaining,
    )
    assert (
        b.reserve(
            replace(unit, operation_id="extra"), auth, 2, {"assertion": grant(right="LIMITED")}
        )
        == "DENY"
    )
    r.observe("request beyond cover", "independent budget denial", remaining=b.remaining)
    r.open("fresh", "care-provider", 3)
    assert b.remaining == 0
    r.observe(
        "new appropriation",
        "separate new lot, prior authority stays exhausted",
        newFunding=r.units("hold:fresh"),
        paid=r.units("care-provider"),
    )


def exit_case(r):
    hidden = r.receipt("TEST_INTERNAL", {"inside": "fixture-only"}, public=False)
    approved = r.receipt("TEST_PORTABLE", {"scope": "approved facts"})
    assert "payload" not in hidden and "salt" not in hidden
    assert approved["payload"] == {"scope": "approved facts"}
    r.open("due", "outside", 7)
    r.observe(
        "export scoped receipt",
        "two real ledger receipt views",
        portable=approved["payload"]["scope"],
        private="payload" in hidden,
    )
    lease, target = migration(r, {}, {"due": 7}, [approved["receipt_id"]], 7)
    assert hidden["receipt_id"] not in target["receipts"]
    r.observe(
        "revoke worker",
        "exclusive writer handoff",
        current=target["owner"] == "first",
        due=target["holds"]["due"],
    )
    with refuses(PermissionError):
        lease.export("first", 0, "other", r.writer)
    r.observe("retry export", "old owner rejected by fence", due=r.units("hold:due"))
    paid = r.settle("due")
    r.observe(
        "settle border liability",
        "local pending lot only",
        due=r.units("hold:due"),
        settled=r.units("outside"),
    )
    assert r.settle("due") == paid
    r.observe("repeat settlement", "duplicate close is replay", settled=r.units("outside"))
    records = [r.ledger.receipt(rid) for rid in target["receipts"]]
    assert all(verify_receipt(record, r.node.public) for record in records)
    r.observe(
        "restore historical grant",
        "portable receipt verifies as history only",
        history=len(records),
    )


def indexed(r):
    # Select a real D183 interval giving 900 live units on a 1,000-share
    # reference lot. Actual protected lots use independent integer rounding.
    horizon = 110_000_000
    floor = advance_index(Q64, horizon)
    buyer = r.open("backing", "seller", 800, end=horizon)
    lien = r.open("lien", "seller", 100, end=horizon)
    r.open("fee-credit", "beneficiary", 20, end=horizon)
    # The separate fee lot must never also become spendable coverage credit.
    cover = Coverage(
        "backing", "lien", str(buyer["shares"]), str(lien["shares"]), str(floor), 800, horizon
    )
    p = plan(900, "funded", deadline=horizon + 100)
    case = PurchaseCase(r, p)

    def verify(order, candidate):
        live = dict(r.conn.execute("SELECT hold_id,shares FROM vouch_holds WHERE status='OPEN'"))
        return (
            order == p
            and candidate == cover
            and live.get(candidate.backing_lot) == int(candidate.buyer_shares)
            and live.get(candidate.lien_lot) == int(candidate.seller_shares)
        )

    def clock():
        return r.time, int(r.money.balance("hold:backing")["index_q64"])

    def client(epoch):
        return case.client(epoch, verify_funding=verify, funding_clock=clock)

    old = client(1)
    old.reserve(p, "case", case.auth, 0, review_at=horizon + 10, coverage=cover)
    cmd = old.execute(p.op, case.auth, 1)
    late = case.payment(cmd)
    assert old.status(p.op, 2)["exposure"] == 900
    r.observe(
        "late payment", "receipt withheld, exposure consumes budget", blocked=old.remaining == 0
    )
    r.time = horizon - 1
    at, index = clock()
    check = old.check_horizon(p.op, at, index)
    assert check["principal"] == 800 and check["buyer_live"] >= 800 and check["seller_live"] >= 100
    normalized = live_value(1000, index)
    assert normalized % 10 == 0
    r.observe(
        "index step",
        "D183 arithmetic on a reference lot",
        index=normalized // 10,
        commons=1000 - normalized,
    )
    fee = r.settle("fee-credit")
    r.observe("apply fee lot once", "one separate local settlement", credit=fee["paid_micro_knc"])
    key = bytes(range(32))
    bundle = old.export(key)
    case.epoch = 2
    new = client(2)
    new.resume(bundle, key)
    with refuses(Refused):
        old.receive(p.op, late)
    assert new.status(p.op, r.time)["exposure"] == 900
    r.observe("migrate", "current handoff, old writer denied", blocked=new.remaining == 0)
    assert r.settle("fee-credit") == fee
    assert (
        r.conn.execute("SELECT count(*) FROM vouch_ops WHERE op_id='close:fee-credit'").fetchone()[
            0
        ]
        == 1
    )
    r.observe("replay old lot", "single durable credit posting", credit=r.units("beneficiary"))
    r.time = horizon
    new.receive(p.op, late)
    state = new.status(p.op, r.time)
    assert state["next_action"] == "REVIEW"
    r.observe(
        "exhaust horizon",
        "late receipt itself checks the coverage horizon",
        breach=state["coverage"] == "COVERAGE_BREACH",
        face=check["principal"],
    )
    with refuses(Refused):
        new.execute(p.op, case.auth, r.time, retry=True)
    assert new.check_horizon(p.op, *clock())["unused_credit"] == 0
    assert new.status(p.op, r.time)["exposure"] == 900
    r.observe(
        "try automatic renewal",
        "execution retry refused, prior exposure retained",
        blocked=new.remaining == 0,
    )


CASES = dict(
    zip(
        (f"JNY-{i:02d}" for i in range(1, 8)),
        (table, derivative, cutover, installed, assisted, exit_case, indexed),
        strict=True,
    )
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES)
    parser.add_argument("--replay", help="comma-separated JNY-03 delivery order")
    args = parser.parse_args()
    if args.replay is not None:
        sequence = args.replay.split(",")
        if args.case != "JNY-03" or not set(sequence) <= set(DELIVERIES) or len(sequence) > 4:
            parser.error("Use --case JNY-03 with one to four of " + ", ".join(DELIVERIES))
    vectors = json.loads(Path(__file__).with_name("journeys.json").read_text())
    assert set(vectors) == set(CASES)
    out = {}
    for case, exercise in CASES.items():
        if args.case and args.case != case:
            continue
        with TemporaryDirectory() as root:
            r = Run(Path(root), vectors[case])
            try:
                if args.replay is not None:
                    out[case] = {
                        "scope": "single-provider component replay",
                        "events": sequence,
                        "outcome": history(r, sequence),
                    }
                else:
                    exercise(r)
                    out[case] = r.report()
            except Exception as exc:
                exc.add_note(f"case={case} completed_observations={len(r.events)}")
                raise
            finally:
                r.conn.close()
    print(json.dumps(out, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
