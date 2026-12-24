"""A dispute outlives the funding of an indexed escrow while a partial refund arrives.

Run with: python -B composition/test_indexed_composition.py --sdk /path/to/sdk
"""
import argparse
from pathlib import Path
import sys
import tempfile
import unittest


class IndexedPartialRefund(unittest.TestCase):
    def test_dispute_beyond_cover_does_not_release_a_partial_refund(self):
        from test_economic_composition import Book, funded
        from wwaa_core.commerce import Refused

        with tempfile.TemporaryDirectory() as folder:
            book = Book(Path(folder) / "shares.db")
            self.addCleanup(book.conn.close)
            rig, cover = funded(book, Path(folder))
            before = int(book.v.snapshot()["index_q64"])
            rig.all(rig.start(coverage=cover))
            remedy = rig.close(refund=4)
            rig.send(0, remedy)
            rig.send(1, remedy)
            # The payment owner answers one tick after the funded period.
            book.time = cover.until + 1
            payment = rig.send(2, remedy, book.time)
            self.assertLess(int(book.v.snapshot()["index_q64"]), before)
            self.assertEqual((payment["proof"]["gross"], payment["proof"]["refund"]), (8, 4))

            state = rig.broker().status("A", book.time)
            self.assertEqual((state["status"], state["coverage"]), ("CLOSING", "COVERAGE_BREACH"))
            # The receipt is recorded, but nothing becomes spendable again.
            self.assertEqual((state["exposure"], state["remaining"]), (8, 12))
            self.assertEqual(state["outcomes"][2]["observed"], "EFFECT_REVERSED")
            self.assertEqual(state["outcomes"][2]["refund"], 4)
            held = book.check()
            self.assertEqual((held["hold:principal"], held["hold:lien"]), (7, 3))
            with self.assertRaises(Refused):
                rig.replace(price=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, required=True)
    sdk = parser.parse_args().sdk.resolve()
    sys.path[:0] = [str(sdk), str(sdk / "tests")]
    unittest.main(argv=[sys.argv[0], "-v"])
