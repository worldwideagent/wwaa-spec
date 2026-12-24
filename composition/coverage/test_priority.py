"""Twelve requirements with grave harm that had no direct test. Run with --sdk PATH."""
import argparse
from dataclasses import replace
from pathlib import Path
import sys
import tempfile
import unittest


def grant(*rights, inputs=()):
    return dict(complete=True, fresh=True, rights=rights, dependencies=inputs)


class Priority(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)
        self.intent = Intent("export", "REDISTRIBUTE", "library", 5, "terms", "pdf",
                             source_revision="root")
        self.auth = Mandate("author", "agent", {"REDISTRIBUTE", "AI_TRAINING", "EVALUATE"},
                            {"library"}, {"public"}, 5, 100,
                            rights={"REDISTRIBUTE", "AI_TRAINING", "EVALUATE"})

    def decision(self, graph, intent=None, auth=None):
        b = Broker(self.auth)
        result = b.reserve(intent or self.intent, auth or self.auth, 1, graph)
        self.assertEqual(b.remaining, 0 if result == "ALLOW" else 5)
        return result

    def test_evaluation_is_separate_from_training(self):  # RGT-004
        graph = {"root": grant("EVALUATE")}
        evaluate = replace(self.intent, action="EVALUATE", rights=("EVALUATE",))
        train = replace(self.intent, action="AI_TRAINING")
        self.assertEqual(self.decision(graph, evaluate), "ALLOW")
        self.assertEqual(self.decision(graph, train), "DENY")
        self.assertEqual(self.decision({"root": grant("AI_TRAINING")}, train), "ALLOW")

    def test_no_implicit_redistribution(self):  # CORE-13
        graph = {"root": grant("REDISTRIBUTE")}
        self.assertEqual(self.intent.rights, ())
        restricted = replace(self.auth, rights={"EVALUATE"})
        self.assertEqual(self.decision(graph, auth=restricted), "DENY")
        self.assertEqual(self.decision(graph), "ALLOW")

    def test_all_export_inputs(self):  # BDR-016
        allow = grant("REDISTRIBUTE")
        graph = {"root": grant("REDISTRIBUTE", inputs=("a", "b")), "a": allow, "b": allow}
        self.assertEqual(self.decision(graph), "ALLOW")
        for key in ("a", "b"):
            self.assertEqual(self.decision(graph | {key: grant("READ")}), "DENY")

    def test_incomplete_egress(self):  # CORE-15
        valid = grant("REDISTRIBUTE")
        self.assertEqual(self.decision({"root": valid}), "ALLOW")
        self.assertEqual(self.decision({"root": valid | {"complete": False}}), "INDETERMINATE")

    def test_root_policy_even_with_permissive_inputs(self):  # RGT-010
        graph = {"root": grant("READ", inputs=("a",)), "a": grant("REDISTRIBUTE")}
        self.assertEqual(self.decision(graph), "DENY")
        graph["root"] = grant("REDISTRIBUTE", inputs=("a",))
        self.assertEqual(self.decision(graph), "ALLOW")

    def reserve(self, rig, plan, **kwargs):
        return rig.b.reserve(plan, "need", rig.auth, 1, review_at=120, **kwargs)

    def test_missing_rights_before_funding(self):  # BDR-007
        rig = Rig(self.path)
        plan = replace(rig.p, intent=replace(rig.p.intent, source_revision="listing"))
        with self.assertRaises(Refused):
            self.reserve(rig, plan)
        self.assertEqual(rig.b.remaining, 10)
        self.assertEqual(self.reserve(rig, plan, grants={"listing": grant()}), "RESERVED")

    def test_revocation_before_dispatch(self):  # RGT-013
        rig = Rig(self.path)
        plan = replace(rig.p, intent=replace(rig.p.intent, source_revision="listing"))
        active = {"listing": grant()}
        self.reserve(rig, plan, grants=active)
        with self.assertRaises(Refused):
            rig.b.execute("A", rig.auth, 2, grants={"listing": grant() | {"revoked": True}})
        self.assertTrue(rig.b.execute("A", rig.auth, 2, grants=active))

    def test_asset_mismatch(self):  # BDR-020
        rig = Rig(self.path)
        with self.assertRaises(Refused):
            self.reserve(rig, replace(rig.p, asset="local-points"))
        self.assertEqual(rig.b.remaining, 10)
        self.assertEqual(self.reserve(rig, rig.p), "RESERVED")

    def test_unsupported_owner_role(self):  # CLS-001
        plan = stay()
        extra = Owner("carrier", "OTHER", "leg", parent=plan.owners[0].key)
        self.assertIn(extra, replace(plan, owners=plan.owners + (extra,)).owners)
        with self.assertRaises(Refused):
            replace(plan, owners=plan.owners + (replace(extra, role="UNKNOWN"),))

    def book(self):
        book = Book(self.path / "shares.db")
        self.addCleanup(book.conn.close)
        return book

    def test_changed_clearing_terms(self):  # CLR-007
        book = self.book()
        with book.tx() as db:
            def apply(claim, action):
                return book.v.clear(db, "batch", claim, action, lambda *_: True)
            apply(CLAIM, "PREPARE")
            with self.assertRaisesRegex(ValueError, "different claim"):
                apply(replace(CLAIM, terms="substitute"), "COMMIT")
            self.assertEqual(book.v.clear_status(db, "batch")["phase"], "PREPARED")
            apply(CLAIM, "COMMIT")
        self.assertEqual(book.check()["author"], CLAIM.shares)

    def test_display_dust_stays_private(self):  # IDX-010
        book = self.book()
        before = book.v.snapshot()
        with book.tx() as db:
            for i in range(10):
                book.v.transfer(db, SPEC_POOL, f"user{i}", 1, f"split{i}")
        book.time += 1
        snap = book.v.snapshot()
        self.assertGreater(snap["sub_unit_account_floor_dust"], 0)
        supply = before["total_shares"]
        owed = supply - supply * int(snap["index_q64"]) // (1 << 64)
        self.assertNotEqual(owed, supply - snap["account_floor_sum"])
        self.assertEqual(snap["endowment_micro_knc"], owed)

    def test_clock_rollback_blocks_posting(self):  # IDX-022
        book = self.book()
        book.time = 10
        with book.tx() as db:
            book.v.transfer(db, SPEC_POOL, "buyer", 1, "first")
        prior = book.check()
        book.time = 9
        with self.assertRaisesRegex(ValueError, "clock rollback"), book.tx() as db:
            book.v.transfer(db, SPEC_POOL, "buyer", 1, "second")
        self.assertEqual(book.check(), prior)
        book.time = 11
        with book.tx() as db:
            book.v.transfer(db, SPEC_POOL, "buyer", 1, "second")
        self.assertGreater(book.check()["buyer"], prior["buyer"])


def load_sdk():
    global Owner, Rig, stay, Book, CLAIM, SPEC_POOL, Broker, Intent, Refused, Mandate
    from test_commerce import Owner, Rig, stay
    from test_economic_composition import Book, CLAIM, SPEC_POOL
    from wwaa_core.broker import Broker, Intent
    from wwaa_core.commerce import Refused
    from wwaa_core.mandate import Mandate


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", required=True, type=Path)
    sdk = parser.parse_args().sdk.resolve()
    sys.path[:0] = [str(sdk), str(sdk / "tests")]
    load_sdk()
    unittest.main(argv=[sys.argv[0], "-v"])
