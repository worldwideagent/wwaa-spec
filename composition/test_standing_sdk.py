"""Optional SDK-specific Temporal Standing witnesses. Run against a trusted checkout.

python -B composition/test_standing_sdk.py --sdk ../sdk-pin --false-hook historical
python -B composition/test_standing_sdk.py --sdk ../sdk-veto --false-hook veto

Rig supplies disposable signatures and a genuine signed EXECUTE command. The
application's apply hook owns the live room check and the two business writes.
DEFEATED and UNRESOLVED below label local refusals, not new SDK wire states.
No external action is sent. The outbox row itself counts as a consequence.
Select the expected behavior in advance. The historical baseline reproduces
false-success receipts. The veto check requires rollback on explicit False.
Both exercise the legacy apply API, including omitted checks and a no-op.
"""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock


def run(sdk, false_hook):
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

        def undo(self, db, p, kind, refund):
            # Only this order owner. The local queue has never been drained.
            self.assertEqual((p.cid, kind, refund), (self.plan.cid, "REVERSE", 0))
            for table in ("bookings", "dispatch_queue"):
                cursor = db.execute(f"DELETE FROM {table} WHERE action=?", (p.cid,))
                self.assertEqual(cursor.rowcount, 1)

        def test_replay_after_reversal_is_historical(self):
            initial = self.attempt(3)
            self.assertEqual(initial, self.observe(1))
            self.assertEqual(initial["receipt"]["fence_version"], "1")
            remedy = self.rig.close(refund=0)
            owner = self.rig.owner(0, apply=self.undo)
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

        def check_false_hook(self, command, change):
            # First decline before any business write. A historical owner
            # signs an effect against an unchanged booking and unchanged queue.
            before, after, disposition = {
                "EXECUTE": (0, 1, "EFFECT_FINAL"),
                "REVERSE": (1, 0, "EFFECT_REVERSED"),
            }[command["kind"]]
            original = commerce.encode(command)
            if false_hook == "historical":
                decline = Mock(return_value=False)
                for _ in range(2):
                    self.tick += 1
                    receipt = self.rig.owner(0, apply=decline).process(self.plan, command, self.tick)
                    self.assertEqual(receipt, self.observe(before, disposition=disposition))
                decline.assert_called_once()
                return

            # Reopen the owner for each attempt. Also veto after staging both
            # writes. Neither a signed success nor a replayable result may escape.
            def staged_veto(*args):
                change(*args)
                return False

            def journal():
                return tuple(self.other.execute(f"SELECT * FROM {table} ORDER BY rowid").fetchall()
                             for table in ("commerce_slots", "commerce_commands"))

            prior = journal()
            for decline in (Mock(return_value=False), Mock(side_effect=staged_veto)):
                self.tick += 1
                self.assertEqual(commerce.encode(command), original)
                signer = Mock(wraps=self.rig.sign(self.plan.owners[0].issuer))
                owner = self.rig.owner(0, apply=decline, signer=signer)
                with self.assertRaisesRegex(commerce.Refused, "^application refused effect$"):
                    owner.process(self.plan, command, self.tick)
                decline.assert_called_once()
                signer.assert_not_called()
                self.assertEqual(journal(), prior)
                self.observe(before)

            # Fresh eligibility allows the original command exactly once.
            perform = Mock(wraps=change)
            for _ in range(2):
                self.tick += 1
                self.assertEqual(commerce.encode(command), original)
                receipt = self.rig.owner(0, apply=perform).process(self.plan, command, self.tick)
                self.assertEqual(receipt, self.observe(after, disposition=disposition))
            perform.assert_called_once()

        def test_false_hook_execute(self):
            self.check_false_hook(self.command, self.guarded)

        def test_false_hook_reverse(self):
            self.assertEqual(self.attempt(3), self.observe(1))
            self.check_false_hook(self.rig.close(refund=0), self.undo)

        def test_noop_none_is_still_a_false_success_in_legacy_api(self):
            # Explicit False handling alone does not verify a postcondition.
            self.other.execute("UPDATE room SET state='CLOSED'")
            noop = Mock(return_value=None)
            receipt = self.attempt(3, noop)
            self.assertEqual(receipt, self.observe(0, disposition="EFFECT_FINAL"))
            self.assertEqual(receipt, self.attempt(4))
            self.assertEqual(receipt, self.observe(0, disposition="EFFECT_FINAL"))
            noop.assert_called_once()
            self.assertEqual(self.checks, 0)

        def test_missing_application_check_is_detectable(self):
            self.other.execute("UPDATE room SET state='CLOSED'")
            self.attempt(3, self.place)  # deliberately nonconforming callback
            self.observe(1)  # witness the forbidden durable writes
            self.assertEqual(self.checks, 0)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(RoomReceiver)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    passed = result.wasSuccessful() and result.testsRun == 12 and not result.skipped
    if passed:
        if false_hook == "historical":
            print("HISTORICAL: reproduced known false success on EXECUTE and REVERSE returning False.")
        else:
            print("VETO: explicit False blocked signing and rolled back EXECUTE and REVERSE.")
        print("Legacy API negative controls reproduced: omitted eligibility and silent no-op (None).")
    return passed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, required=True)
    parser.add_argument("--false-hook", choices=("historical", "veto"), default="historical",
                        help="expect historical false success (default for evidence pin) or explicit veto")
    args = parser.parse_args()
    sys.exit(0 if run(args.sdk.resolve(), args.false_hook) else 1)
