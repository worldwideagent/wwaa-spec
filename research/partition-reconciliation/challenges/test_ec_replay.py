"""Run python -B -m unittest discover -s challenges -p test_ec_replay.py -v."""

import json
import unittest
from contextlib import closing
from itertools import permutations

if __package__:
    from .ec_replay import HERE, History, assess, fixtures, replay, two_stores
else:
    from ec_replay import HERE, History, assess, fixtures, replay, two_stores


class Corrections(unittest.TestCase):
    def setUp(self):
        self.f = fixtures()["EC-01"]
        self.expected = {
            "tuesday": {"state": "HISTORICAL_VIEW", "revision": "r1",
                        "issuer": "Alice", "employer": "Acme", "witnesses": ["w1"]},
            "friday": {"state": "HISTORICAL_VIEW", "revision": "r2",
                       "issuer": "editor", "employer": "Beta", "witnesses": []},
        }

    def test_reverse_import_reopen_and_renew(self):
        trace = two_stores(self.f)
        self.assertEqual(trace["received"], ["s1", "r2", "w1", "r1"])
        self.assertEqual(trace["friday_trace"], ["GAP"] * 3 + ["HISTORICAL_VIEW"])
        self.assertEqual(trace["source_views"], self.expected)
        self.assertEqual(trace["fresh_attestation"], dict(self.expected["friday"], witnesses=["w2"]))

    def test_every_delivery_order_with_duplicate(self):
        for order in permutations(self.f["events"]):
            with closing(History(":memory:", "A")) as db:
                for row in order:
                    db.receive(row)
                    db.receive(row)
                for name, cut in self.f["cuts"].items():
                    self.assertEqual(db.query(cut, self.f["valid_day"]), self.expected[name])

    def test_no_implicit_latest_wins(self):
        with closing(History(":memory:", "A")) as db:
            for row in self.f["events"][:3]:
                db.receive(row)
            self.assertEqual(db.query(3, self.f["valid_day"]),
                             {"state": "REVIEW", "tips": ["r1", "r2"]})

    def test_missing_position_is_a_gap_even_without_a_replacement(self):
        # Only s1 at a later position, or a claim behind a missing one. No link names what is missing.
        later = dict(self.f["events"][0], pos=3)
        for rows in ([later], [self.f["events"][0], later | {"id": "r9"}]):
            with closing(History(":memory:", "A")) as db:
                for row in rows:
                    db.receive(row)
                self.assertEqual(db.query(3, self.f["valid_day"]), {"state": "GAP"})

    def test_conflicting_identity_or_position_is_rejected(self):
        with closing(History(":memory:", "A")) as db:
            r1 = self.f["events"][0]
            db.receive(r1)
            for override in ({"id": "other"}, {"pos": 9}, {"employer": "Other"}):
                with self.assertRaises(ValueError):
                    db.receive(dict(r1, **override))
            self.assertEqual(db.export(), [r1])


class Grants(unittest.TestCase):
    def setUp(self):
        self.f = fixtures()["EC-04"]

    def quote(self):
        return assess(self.f, "surviving")["uses"]["u2"]["decision"]

    def test_accepted_rules_and_fee_survival(self):
        for case, decision, total in [("surviving", "ALLOW", 10),
                                      ("retrieve_only", "DENY_ACTION", 3),
                                      ("expired", "DENY_WINDOW", 3)]:
            event = assess(self.f, case)
            self.assertEqual(event["uses"]["u1"]["earned_units"], 3)
            self.assertEqual(event["uses"]["u2"]["decision"], decision)
            self.assertEqual(event["total_earned_units"], total)

    def test_catalog_is_not_accepted_grant(self):
        self.f["replacement_offer"]["actions"] = ["retrieve", "quote"]
        event = assess(self.f, "retrieve_only")
        self.assertEqual(event["uses"]["u2"]["decision"], "DENY_ACTION")

    def test_inclusive_start_exclusive_expiry(self):
        self.f["grant"]["expires_at"] = self.f["uses"][1]["at"]
        self.f["grant"]["accepted_at"] = self.f["uses"][0]["at"]
        result = assess(self.f, "surviving")
        self.assertEqual(result["uses"]["u1"]["decision"], "ALLOW")
        self.assertEqual(result["uses"]["u2"]["decision"], "DENY_WINDOW")

    def test_exact_binding_and_duty(self):
        original = self.f["uses"][1]
        for key in ("article", "work", "revision", "holder", "grant", "purpose"):
            self.f["uses"][1] = dict(original, **{key: "another"})
            self.assertEqual(self.quote(), "DENY_SCOPE")
        self.f["uses"][1] = dict(original, credit=None)
        self.assertEqual(self.quote(), "DENY_ATTRIBUTION")

    def test_missing_or_stale_is_not_revocation(self):
        self.f["status"]["fresh_until"] = "2026-12-22T12:00:00Z"
        self.assertEqual(self.quote(), "INDETERMINATE")
        self.f["status"] = None
        self.assertEqual(self.quote(), "INDETERMINATE")

    def test_prospective_revocation(self):
        self.f["status"]["revoked_at"] = "2026-12-22T12:00:00Z"
        result = assess(self.f, "surviving")
        self.assertEqual(result["uses"]["u2"]["decision"], "DENY_REVOKED")
        self.assertEqual(result["total_earned_units"], 3)

    def test_reordered_retry_and_conflict(self):
        result = assess(self.f, "surviving")
        self.f["uses"].reverse()
        self.f["uses"].append(self.f["uses"][0].copy())
        self.assertEqual(assess(self.f, "surviving"), result)
        self.f["uses"][-1]["at"] = "2026-12-22T12:02:00Z"
        with self.assertRaises(ValueError):
            assess(self.f, "surviving")


class Artifact(unittest.TestCase):
    def test_reference_output(self):
        self.assertEqual(replay(), json.loads((HERE / "results.json").read_text()))


if __name__ == "__main__":
    unittest.main()
