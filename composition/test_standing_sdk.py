"""Optional SDK-specific Temporal Standing witnesses. Run against a trusted checkout.

python -B composition/test_standing_sdk.py --sdk ../wwaa

Rig supplies disposable signatures and a genuine signed EXECUTE command. The
application's apply hook owns the live room check and the two business writes.
DEFEATED and UNRESOLVED below label local refusals, not new SDK wire states.
No external action is sent. The outbox row itself counts as a consequence.
Two negative controls expose what the adapter leaves to the application.
Omitting the check allows execution. Returning False does not veto a receipt.
"""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest


def run(sdk):
    sys.path[:0] = [str(sdk), str(sdk / "tests")]
    import test_commerce
    from wwaa_core import commerce

    for module, relative in [(test_commerce, "tests/test_commerce.py"),
                             (commerce, "wwaa_core/commerce.py")]:
        if Path(module.__file__).resolve() != (sdk / relative).resolve():
            raise RuntimeError(f"Wrong SDK source for {relative}")

    class RoomReceiver(unittest.TestCase):
        def setUp(self):
            folder = TemporaryDirectory()
            self.addCleanup(folder.cleanup)
            self.rig = test_commerce.Rig(Path(folder.name))
            self.plan = self.rig.p
            self.grant = self.rig.auth
            self.path = self.rig.owner(0).path
            # An independent connection observes only committed business effects.
            self.other = sqlite3.connect(self.path, isolation_level=None, timeout=0)
            self.addCleanup(self.other.close)
            self.other.executescript("""
                CREATE TABLE room (state TEXT);
                INSERT INTO room VALUES ('OPEN');
                CREATE TABLE bookings (action TEXT);
                CREATE TABLE dispatch_queue (action TEXT);
            """)
            self.command = self.rig.start()
            self.original = commerce.encode(self.command)
            self.checks = 0
            self.tick = 2
            self.observe(0)

        def place(self, db, p, kind, refund):
            # No uniqueness constraint that could hide duplicate execution.
            self.assertEqual((p.cid, kind, refund), (self.plan.cid, "EXECUTE", 0))
            db.execute("INSERT INTO bookings VALUES (?)", (p.cid,))
            db.execute("INSERT INTO dispatch_queue VALUES (?)", (p.cid,))

        def guarded(self, db, p, kind, refund, after_read=None):
            self.checks += 1
            state = db.execute("SELECT state FROM room").fetchone()[0]
            if state != "OPEN":
                raise commerce.Refused("DEFEATED" if state == "CLOSED" else "UNRESOLVED")
            if after_read:
                after_read()
            self.place(db, p, kind, refund)

        def attempt(self, tick, apply=None):
            self.assertGreater(tick, self.tick)
            self.tick = tick
            self.assertEqual(self.rig.auth, self.grant)
            self.assertEqual(self.rig.current, self.plan.owners[0].epoch)
            self.assertLess(tick, min(self.grant.expires_at, self.plan.accept_until,
                                      self.plan.retry_until))
            self.assertEqual(commerce.encode(self.command), self.original)
            # Reopen the owner each time. No reliance on process-local replay state.
            owner = self.rig.owner(0, apply=self.guarded if apply is None else apply)
            result = owner.process(self.plan, self.command, tick)
            commerce.validate(result, self.plan, self.plan.owners[0], self.rig.verify)
            return result

        def observe(self, n, *, disposition=None):
            # Check both durable tables and the receiver's independently read status.
            with closing(sqlite3.connect(self.path)) as reader:
                for table in ("bookings", "dispatch_queue"):
                    self.assertEqual(reader.execute(f"SELECT action FROM {table}").fetchall(),
                                     [(self.plan.cid,)] * n)
            status = self.rig.owner(0).status(self.plan, self.tick)
            body = commerce.validate(status, self.plan, self.plan.owners[0], self.rig.verify)
            self.assertEqual(body["disposition"], disposition or ("EFFECT_FINAL" if n else "PENDING"))
            # No receipt has reached the broker. Its original exposure must survive.
            self.assertEqual(self.rig.broker().remaining, self.grant.budget - self.plan.intent.amount)
            return status

        def refuse(self, tick, reason, apply=None):
            with self.assertRaisesRegex(commerce.Refused, f"^{reason}$"):
                self.attempt(tick, apply)
            self.observe(0)

        def test_preserved_same_command_once(self):
            first = self.attempt(3)
            self.assertEqual(first, self.observe(1))
            self.assertEqual(first, self.attempt(4))
            self.assertEqual(first, self.observe(1))
            self.assertEqual(self.checks, 1)

        def test_change_wins_after_positive_preflight(self):
            self.assertEqual(self.other.execute("SELECT state FROM room").fetchone(), ("OPEN",))
            self.other.execute("UPDATE room SET state='CLOSED'")
            self.refuse(3, "DEFEATED")
            self.refuse(4, "DEFEATED")
            self.assertEqual(self.checks, 2)

        def test_unresolved_retries_then_fresh_local_authority(self):
            self.other.execute("UPDATE room SET state=NULL")
            self.refuse(3, "UNRESOLVED")
            self.refuse(4, "UNRESOLVED")
            self.other.execute("UPDATE room SET state='OPEN'")
            recovered = self.attempt(5)
            self.assertEqual(recovered, self.observe(1))
            self.assertEqual(recovered, self.attempt(6))
            self.observe(1)
            self.assertEqual(self.checks, 3)

        def test_change_competes_after_final_read_before_commit(self):
            # Same database only. BEGIN IMMEDIATE has ordered the writers.
            def compete():
                with self.assertRaises(sqlite3.OperationalError) as blocked:
                    self.other.execute("UPDATE room SET state='CLOSED'")
                self.assertEqual(blocked.exception.sqlite_errorcode, sqlite3.SQLITE_BUSY)

            first = self.attempt(3, lambda *args: self.guarded(*args, after_read=compete))
            self.assertEqual(first, self.observe(1))
            self.other.execute("UPDATE room SET state='CLOSED'")
            self.assertEqual(first, self.attempt(4))
            self.observe(1)
            self.assertEqual(self.checks, 1)

        def test_independent_authority_unreachable_with_stale_positive(self):
            # Simulated authority. No remote call or positive remote commit inside
            # the SQLite transaction. A cached observation conveys no reserved right.
            remote = {"room": "OPEN", "reachable": True}
            cached = remote["room"]
            remote.update(room="CLOSED", reachable=False)

            def require_remote(db, p, kind, refund):
                if not remote["reachable"]:
                    raise commerce.Refused("UNRESOLVED")
                if remote["room"] == "CLOSED":
                    raise commerce.Refused("DEFEATED")
                raise commerce.Refused("UNRESOLVED")  # no enforceable remote fence

            self.assertEqual(cached, "OPEN")
            self.refuse(3, "UNRESOLVED", require_remote)
            self.refuse(4, "UNRESOLVED", require_remote)
            remote["reachable"] = True
            self.refuse(5, "DEFEATED", require_remote)
            remote["room"] = "OPEN"
            self.refuse(6, "UNRESOLVED", require_remote)  # still no through-use guarantee

        def test_committed_ack_lost_then_room_closed(self):
            lost = self.attempt(3)  # do not deliver it to the broker
            self.assertEqual(lost, self.observe(1))
            self.other.execute("UPDATE room SET state='CLOSED'")
            recovered = self.attempt(4)
            self.assertEqual(recovered, lost)
            self.assertEqual(recovered, self.observe(1))
            self.assertEqual(self.checks, 1)

        def test_replay_after_reversal_is_historical(self):
            initial = self.attempt(3)
            self.assertEqual(initial, self.observe(1))
            self.assertEqual(initial["receipt"]["fence_version"], "1")

            def undo(db, p, kind, refund):
                # Only this order owner. The local queue has never been drained.
                self.assertEqual((p.cid, kind, refund), (self.plan.cid, "REVERSE", 0))
                for table in ("bookings", "dispatch_queue"):
                    cursor = db.execute(f"DELETE FROM {table} WHERE action=?", (p.cid,))
                    self.assertEqual(cursor.rowcount, 1)

            remedy = self.rig.close(refund=0)
            owner = self.rig.owner(0, apply=undo)
            reversal = owner.process(self.plan, remedy, 4)
            body = commerce.validate(reversal, self.plan, self.plan.owners[0], self.rig.verify)
            self.assertEqual((body["disposition"], body["fence_version"]), ("EFFECT_REVERSED", "2"))
            self.assertEqual(body["close_request_id"], remedy["command_id"])
            self.tick = 4
            self.assertEqual(reversal, self.observe(0, disposition="EFFECT_REVERSED"))
            self.assertEqual(reversal, owner.process(self.plan, remedy, 5))
            self.tick = 5
            self.assertEqual(reversal, self.observe(0, disposition="EFFECT_REVERSED"))
            self.assertEqual(initial, self.attempt(6))
            self.assertEqual(reversal, self.observe(0, disposition="EFFECT_REVERSED"))
            self.assertEqual(self.checks, 1)

        def test_hook_exception_rolls_back_booking_and_queue_before_retry(self):
            def abort(db, *args):
                self.place(db, *args)
                raise commerce.Refused("UNRESOLVED")

            self.refuse(3, "UNRESOLVED", abort)
            first = self.attempt(4)
            self.assertEqual(first, self.observe(1))
            self.assertEqual(first, self.attempt(5))
            self.observe(1)
            self.assertEqual(self.checks, 1)

        def test_false_hook_return_does_not_veto_journal_transition(self):
            # Negative control. In the reviewed revisions a boolean return leaves a
            # false success in the slot. An SDK that treats False as a veto must
            # refuse and leave nothing behind. No third outcome is acceptable.
            def invalid_veto(*args):
                return False

            self.other.execute("UPDATE room SET state='CLOSED'")
            try:
                receipt = self.attempt(3, invalid_veto)
            except commerce.Refused:
                self.observe(0)
                self.assertEqual(self.checks, 0)
                return
            self.assertEqual(receipt, self.observe(0, disposition="EFFECT_FINAL"))
            self.assertEqual(receipt, self.attempt(4))
            self.assertEqual(receipt, self.observe(0, disposition="EFFECT_FINAL"))
            self.assertEqual(self.checks, 0)

        def test_missing_application_check_is_detectable(self):
            self.other.execute("UPDATE room SET state='CLOSED'")
            self.attempt(3, self.place)  # deliberately nonconforming callback
            self.observe(1)  # witness the forbidden durable writes
            self.assertEqual(self.checks, 0)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(RoomReceiver)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return result.wasSuccessful() and result.testsRun == 10 and not result.skipped


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, required=True)
    sys.exit(0 if run(parser.parse_args().sdk.resolve()) else 1)
