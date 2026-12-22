# SPDX-License-Identifier: Apache-2.0
"""Offline illustrations for challenges/README.md, not a protocol verifier."""

import json
import unittest
from itertools import permutations
from pathlib import Path


class ChallengeExamples(unittest.TestCase):
    def test_01_corrections(self):
        # (recorded day, valid from, revision, employer). Imported out of order.
        history = [(5, 1, "r2", "Beta"), (2, 1, "r1", "Acme")]
        confirmations = {("Alice", "r1")}

        def as_of(known_on, valid_on):
            _, _, rev, employer = max(
                row for row in history if row[0] <= known_on and row[1] <= valid_on
            )
            return employer, ("Alice", rev) in confirmations

        self.assertEqual(as_of(2, 1), ("Acme", True))
        self.assertEqual(as_of(5, 1), ("Beta", False))
        confirmations.add(("Alice", "r2"))
        self.assertEqual(as_of(5, 1), ("Beta", True))

    def test_02_exclusive_choice(self):
        # Model serial commit orders, not real locking or crash durability.
        def reserve(choices):
            remaining = 300
            held = set()
            for choice in choices:
                if choice not in held and remaining >= 140:
                    held.add(choice)
                    remaining -= 140
            return len(held), remaining

        for first, second in permutations(("A", "B")):
            same = {first: "pair", second: "pair"}
            self.assertEqual(reserve([same[first], same[second], same[second]]), (1, 160))
            self.assertEqual(reserve([first, second]), (2, 20))

    def test_03_receipt_bytes(self):
        # ASCII example only. No signature operations or general canonicalizer.
        path = (Path(__file__).resolve().parents[1] / "docs" / "v5.6"
                / "conformance" / "receipts" / "valid.json")
        original = json.loads(path.read_text(encoding="utf-8"))[0]["receipt"]

        def covered(record):
            fields = {k: v for k, v in record.items() if k != "signature"}
            return json.dumps(fields, sort_keys=True, separators=(",", ":")).encode("ascii")

        other = dict(reversed(list(original.items())))
        other["signature"] = "different-placeholder"
        self.assertEqual(covered(original), covered(other))
        self.assertNotEqual(covered(original), covered(dict(other, slice_id="other")))
        self.assertNotEqual(covered(dict(other, child_refs=["a", "b"])),
                            covered(dict(other, child_refs=["b", "a"])))

    def test_04_license_change(self):
        # Minutes since midnight UTC. Updating an offer cannot edit a prior grant.
        accepted = {"revision": "R", "uses": {"retrieve", "quote"}, "until": 780}

        def permits(grant, action, minute):
            return (grant["revision"] == "R" and action in grant["uses"]
                    and minute < grant["until"])

        self.assertTrue(permits(accepted, "retrieve", 719))
        self.assertTrue(permits(accepted, "quote", 721))
        self.assertFalse(permits(dict(accepted, uses={"retrieve"}), "quote", 721))
        self.assertFalse(permits(dict(accepted, until=720), "quote", 721))

    def test_05_status_parity(self):
        def observes_read_only(trace):
            return set(trace) <= {"status", "audit", "not-found"}

        ui = ["status", "audit", "not-found"]
        tool = ["status", "enqueue-purchase", "not-found"]
        self.assertEqual(ui[-1], tool[-1])
        self.assertTrue(observes_read_only(ui))
        self.assertFalse(observes_read_only(tool))

    def test_06_portable_evidence(self):
        # Assume the verifier has independently checked issuer roles.
        def delivery(records):
            return "supported" if ("recipient-service", "delivered", "M") in records else "unknown"

        pair = [("agent", "requested", "M"), ("provider", "accepted", "M")]
        for order in permutations(pair):
            self.assertEqual(delivery(order), "unknown")
            self.assertEqual(delivery(order + (("recipient-service", "delivered", "N"),)), "unknown")
            self.assertEqual(delivery(order + (("agent", "delivered", "M"),)), "unknown")
            self.assertEqual(delivery(order + (("recipient-service", "delivered", "M"),)), "supported")

    def test_07_discovery(self):
        # (score, audience allowed, current endpoint, endpoint with fresh evidence)
        cards = {"A": (90, False, "a", "a"), "B": (80, True, "b", None),
                 "C": (10, True, "c", "c")}

        def routes():
            eligible = [(score, name) for name, (score, allowed, url, verified) in cards.items()
                        if allowed and url == verified]
            return [name for _, name in sorted(eligible, reverse=True)]

        self.assertEqual(routes(), ["C"])
        cards["B"] = (80, True, "b", "b")
        self.assertEqual(routes(), ["B", "C"])
        cards["B"] = (80, True, "new", "b")
        self.assertEqual(routes(), ["C"])
        self.assertEqual(set(cards), {"A", "B", "C"})

    def test_08_disclosure(self):
        outbox = []
        grants = {("summary", "S", "diagnostics")}

        def dispatch(payload, recipient, purpose):
            if (payload, recipient, purpose) in grants:
                outbox.append((payload, recipient))

        dispatch("raw", "S", "diagnostics")
        dispatch("summary", "outside", "diagnostics")
        dispatch("summary", "S", "training")
        self.assertEqual(outbox, [])
        dispatch("summary", "S", "diagnostics")
        grants.clear()
        dispatch("summary", "S", "diagnostics")
        self.assertEqual(outbox, [("summary", "S")])

    def test_09_event_replay(self):
        # Single merchant. Retain event identity separately from current status.
        journal = {}

        def accept(event_id, revision, status, amount):
            event = (revision, status, amount)
            if event_id in journal:
                return "duplicate" if journal[event_id] == event else "conflict"
            journal[event_id] = event
            return "recorded"

        capture = ("E1", 1, "captured", 480)
        refund = ("E2", 2, "refunded", 480)
        self.assertEqual(accept(*refund), "recorded")
        self.assertEqual(accept(*capture), "recorded")
        self.assertEqual(accept(*capture), "duplicate")
        self.assertEqual(accept(*refund), "duplicate")
        self.assertEqual(accept("E1", 1, "captured", 481), "conflict")
        self.assertEqual(max(journal.values()), (2, "refunded", 480))
        self.assertEqual(len(journal), 2)

    def test_10_retry_expiry(self):
        # Latest possible acceptance time, seconds since the first attempt.
        def next_step(latest, authorized=True, identical=True):
            if latest is not None and latest < 86400 and authorized and identical:
                return "retry eligible"
            return "reconcile; retain USD 480"

        self.assertEqual(next_step(86399), "retry eligible")
        for latest in (86400, 3 * 86400, None):
            self.assertEqual(next_step(latest), "reconcile; retain USD 480")
        self.assertEqual(next_step(3600, authorized=False), "reconcile; retain USD 480")
        self.assertEqual(next_step(3600, identical=False), "reconcile; retain USD 480")


if __name__ == "__main__":
    unittest.main()
