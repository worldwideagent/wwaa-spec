"""Cross-runtime receiver experiment. Run with --sdk /path/to/trusted/wwaa and Node 24."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import asdict
import http.client
import json
from pathlib import Path
import secrets
import selectors
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat, load_pem_public_key

LAB = Path(__file__).resolve().parent / "downstream"


def line(process):
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ)
        if not selector.select(10):
            raise TimeoutError("no test peer response")
    value = process.stdout.readline()
    if not value:
        raise RuntimeError(f"test peer exited {process.poll()}")
    return value.strip()


def stop(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
    process.stdin.close()
    process.stdout.close()


def run(sdk):
    sys.path[:0] = [str(sdk), str(sdk / "tests")]
    import test_commerce
    from wwaa_core import commerce
    from wwaa_core.canonical import unb64
    for module, relative in [(test_commerce, "tests/test_commerce.py"),
                             (commerce, "wwaa_core/commerce.py")]:
        if Path(module.__file__).resolve() != (sdk / relative).resolve():
            raise RuntimeError(f"Wrong SDK source for {relative}")

    class BrokerFixture(test_commerce.Rig):
        def verify(self, key, msg, sig):
            if key != "inventory":
                return super().verify(key, msg, sig)
            try:
                self.inventory_key.verify(unb64(sig, 64), msg)
            except (InvalidSignature, ValueError):
                return False
            return True

    class Downstream(unittest.TestCase):
        def setUp(self):
            folder = TemporaryDirectory()
            self.addCleanup(folder.cleanup)
            root = Path(folder.name)
            self.down = root / "owner"
            self.up = root / "queue"
            self.down.mkdir()
            self.up.mkdir()
            self.rig = BrokerFixture(root)
            del self.rig.keys["inventory"]  # only the other process can sign for inventory
            self.p = self.rig.p
            self.cmd = self.rig.start()  # broker has registered all three owners
            # Fixture assumption: external writer epoch holds through handoff.
            # This value lives outside the restorable queue database.
            self.current_writer = 1
            self.access = secrets.token_hex(24)
            enrollment = dict(plan=asdict(self.p), access=self.access,
                              guest=self.rig.keys["guest"].public_key().public_bytes(
                                  Encoding.PEM, PublicFormat.SubjectPublicKeyInfo).decode())
            (self.down / "enrollment.json").write_text(json.dumps(enrollment))
            self.start_owner()
            self.db = sqlite3.connect(self.up / "jobs.db", isolation_level=None)
            self.addCleanup(self.db.close)
            self.db.executescript("""
                CREATE TABLE lease_permission(decision TEXT, writer INTEGER);
                INSERT INTO lease_permission VALUES ('OPEN', 1);
                CREATE TABLE job(action TEXT PRIMARY KEY, command TEXT, phase TEXT, attempts INTEGER);
            """)
            self.check_inventory(0)
            self.assertEqual(self.rig.b.remaining, 2)

        def start_owner(self):
            self.owner = subprocess.Popen(["node", str(LAB / "receiver.mjs")], cwd=self.down,
                                          text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            self.addCleanup(stop, self.owner)
            hello = json.loads(line(self.owner))
            self.port = hello["port"]
            if hasattr(self, "pinned"):
                self.assertEqual(self.pinned, hello["pub"])
            else:
                self.pinned = hello["pub"]
                self.rig.inventory_key = load_pem_public_key(self.pinned.encode())

        def operator(self, change):
            # Test-only controls on receiver stdin. No control API on the worker path.
            self.owner.stdin.write(change + "\n")
            self.owner.stdin.flush()
            return json.loads(line(self.owner))

        def admit(self):
            with commerce.transaction(self.up / "jobs.db") as db:
                db.execute("""INSERT OR IGNORE INTO job SELECT ?,?,'READY',0
                              FROM lease_permission WHERE decision='OPEN' AND writer=?""",
                           (self.p.cid, commerce.encode(self.cmd), self.current_writer))

        def phase(self):
            return self.db.execute("SELECT phase, attempts FROM job").fetchone()

        def worker(self, after_lease=None):
            proc = subprocess.Popen([sys.executable, "-B", str(LAB / "worker.py")], cwd=self.up,
                                    text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            try:
                route = dict(access=self.access, port=self.port, action=self.p.cid, writer=self.current_writer,
                             pause=after_lease is not None)
                proc.stdin.write(json.dumps(route) + "\n")
                proc.stdin.flush()
                if after_lease:
                    self.assertEqual(line(proc), "LEASED")
                    after_lease()
                    proc.stdin.write("continue\n")
                    proc.stdin.flush()
                result = json.loads(line(proc))
                self.assertEqual(proc.wait(timeout=5), 0)
                return result
            finally:
                stop(proc)

        def rpc(self, command=None):
            with closing(http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)) as conn:
                data = None if command is None else commerce.encode(command)
                conn.request("GET" if data is None else "POST", "/status" if data is None else "/command",
                             body=data, headers={"Authorization": "Bearer " + self.access})
                res = conn.getresponse()
                return res.status, json.loads(res.read())

        def check_inventory(self, count, revision=1):
            # Independent reader of actual effects. Never infer these counts from receipts.
            path = (self.down / "inventory.db").as_uri() + "?mode=ro"
            with closing(sqlite3.connect(path, uri=True)) as db:
                rows = db.execute("SELECT action,slot,revision FROM allocated").fetchall()
                self.assertEqual(rows, [(self.p.cid, self.p.owners[1].key, revision)] * count)
                return db.execute("SELECT COUNT(*) FROM result").fetchone()[0]

        def decisions(self):
            path = (self.down / "inventory.db").as_uri() + "?mode=ro"
            with closing(sqlite3.connect(path, uri=True)) as db:
                return db.execute("SELECT revision,outcome FROM decisions WHERE action=? ORDER BY rowid",
                                  (self.p.cid,)).fetchall()

        def audit_effects(self, known_rooms):
            # Independent test oracle built from the operator's controlled history.
            path = (self.down / "inventory.db").as_uri() + "?mode=ro"
            with closing(sqlite3.connect(path, uri=True)) as db:
                for action, slot, revision in db.execute("SELECT * FROM allocated"):
                    self.assertEqual((action, slot), (self.p.cid, self.p.owners[1].key))
                    self.assertEqual(known_rooms.get(revision), "OPEN", "unauthorized allocation")

        def observe(self, response, disposition):
            status, item = response
            self.assertEqual(status, 200)
            body = commerce.validate(item, self.p, self.p.owners[1], self.rig.verify)
            self.assertEqual(body["disposition"], disposition)
            self.rig.b.receive(self.p.op, item)
            if disposition != "PENDING":
                self.db.execute("UPDATE job SET phase='ACKED' WHERE phase='IN_FLIGHT'")
            return item

        def delivery(self, disposition, after_lease=None):
            result = self.worker(after_lease)
            self.assertTrue(result["sent"])
            return self.observe((result["code"], result["item"]), disposition)

        def test_01_admission_is_consequential(self):
            for gate in ("CLOSED", "GAP"):
                self.db.execute("UPDATE lease_permission SET decision=?", (gate,))
                self.admit()
                self.assertIsNone(self.phase())
                self.assertFalse(self.worker()["sent"])
                self.assertEqual(self.check_inventory(0), 0)
                self.assertEqual(self.rig.b.remaining, 2)

        def test_02_enqueue_is_not_completion_and_dispatch_has_its_own_gate(self):
            self.admit()
            self.admit()
            self.assertEqual(self.phase(), ("READY", 0))
            self.db.execute("UPDATE lease_permission SET decision='CLOSED'")
            self.assertFalse(self.worker()["sent"])
            self.assertEqual(self.check_inventory(0), 0)
            self.observe(self.rpc(), "PENDING")
            self.assertEqual(self.rig.b.remaining, 2)

        def test_03_material_change_after_lease(self):
            self.admit()
            self.delivery("PENDING", lambda: self.operator("CLOSED"))
            self.assertEqual(self.decisions(), [(2, "DEFEATED")])
            self.assertEqual(self.check_inventory(0), 0)
            self.assertEqual(self.phase(), ("IN_FLIGHT", 1))
            self.assertEqual(self.rig.b.remaining, 2)

        def test_04_unknown_then_authorized_retry(self):
            self.admit()
            self.operator("GAP")
            self.delivery("PENDING")
            self.assertEqual(self.decisions(), [(2, "UNRESOLVED")])
            self.assertEqual(self.check_inventory(0), 0)
            self.assertFalse(self.worker()["sent"])
            self.observe(self.rpc(), "PENDING")
            self.assertEqual(self.rig.b.remaining, 2)
            self.operator("OPEN")
            # Explicit retry of the original, bound, deduplicated instruction.
            retry = self.rig.b.execute(self.p.op, self.rig.auth, 5, retry=True)
            self.assertEqual(retry, self.cmd)
            updated = self.db.execute("""UPDATE job SET phase='READY' WHERE phase='IN_FLIGHT'
                                         AND action=? AND command=?""", (self.p.cid, commerce.encode(retry)))
            self.assertEqual(updated.rowcount, 1)
            self.delivery("EFFECT_FINAL")
            self.assertEqual(self.phase(), ("ACKED", 2))
            self.assertEqual(self.check_inventory(1, 3), 1)
            self.assertEqual(self.decisions(), [(2, "UNRESOLVED"), (3, "PRESERVED")])
            self.audit_effects({1: "OPEN", 2: "GAP", 3: "OPEN"})

        def test_05_fence_beats_leased_copy(self):
            self.admit()
            def cancel():
                self.db.execute("UPDATE lease_permission SET decision='CLOSED'")
                close = self.rig.close()
                self.rig.send(0, close)
                self.rig.send(2, close)
                self.assertEqual(self.rig.b.remaining, 2)
                self.observe(self.rpc(close), "FENCED_UNUSED")
                self.assertEqual(self.rig.b.remaining, 10)
            self.delivery("FENCED_UNUSED", cancel)
            self.assertEqual(self.check_inventory(0), 1)
            self.assertEqual(self.rig.b.remaining, 10)
            self.observe(self.rpc(self.cmd), "FENCED_UNUSED")

        def test_06_commit_beats_fence(self):
            self.admit()
            item = self.delivery("EFFECT_FINAL")
            self.assertEqual(self.check_inventory(1), 1)
            self.assertEqual(self.observe(self.rpc(self.rig.close()), "EFFECT_FINAL"), item)
            self.assertEqual(self.check_inventory(1), 1)
            self.assertEqual(self.rig.b.remaining, 2)

        def crash(self, when):
            self.admit()
            self.operator(when)
            self.assertTrue(self.worker()["unknown"])
            self.assertEqual(self.owner.wait(timeout=5), 70 if when == "die-before" else 71)
            self.assertEqual(self.phase(), ("IN_FLIGHT", 1))
            self.assertEqual(self.rig.b.remaining, 2)
            self.assertFalse(self.worker()["sent"])
            self.start_owner()
            self.operator("CLOSED")

        def test_07_process_death_before_commit(self):
            self.crash("die-before")
            self.assertEqual(self.check_inventory(0), 0)
            self.observe(self.rpc(), "PENDING")
            self.observe(self.rpc(self.cmd), "PENDING")
            self.assertEqual(self.check_inventory(0), 0)
            self.assertEqual(self.rig.b.remaining, 2)

        def test_08_process_death_after_commit_before_reply(self):
            self.crash("die-after")
            self.assertEqual(self.check_inventory(1), 1)
            item = self.observe(self.rpc(), "EFFECT_FINAL")
            self.assertEqual(self.observe(self.rpc(self.cmd), "EFFECT_FINAL"), item)
            self.assertEqual(self.check_inventory(1), 1)
            self.assertEqual(self.rig.b.remaining, 2)

        def test_09_concurrent_delivery_aliases(self):
            self.admit()
            commands = [self.cmd, self.cmd] + [
                commerce.signed(commerce.request(self.p, "EXECUTE", alias),
                                commerce.REQUEST, self.rig.sign("guest"))
                for alias in ("alias1", "alias2")
            ]
            with ThreadPoolExecutor(max_workers=4) as pool:
                responses = list(pool.map(self.rpc, commands))
            packages = [self.observe(r, "EFFECT_FINAL") for r in responses]
            self.assertTrue(all(item == packages[0] for item in packages))
            self.assertEqual(self.check_inventory(1), 1)
            self.assertEqual(self.delivery("EFFECT_FINAL"), packages[0])
            self.assertEqual(self.check_inventory(1), 1)

        def test_10_changed_scope_rejected_even_on_replay(self):
            self.admit()
            self.delivery("EFFECT_FINAL")
            for change in ({"principal_scope": "another-guest"}, {"action_intent_digest": "other"}):
                body = dict(self.cmd, **change)
                body.pop("signature")
                changed = commerce.signed(body, commerce.REQUEST, self.rig.sign("guest"))
                self.assertEqual(self.rpc(changed), (400, {}))
            self.assertEqual(self.check_inventory(1), 1)

        def test_11_callback_noop_and_invalid_completion(self):
            self.admit()
            self.operator("noop")
            self.assertEqual(self.worker(), {"sent": True, "code": 500, "item": {}})
            self.assertEqual(self.check_inventory(0), 0)
            _, pending = self.rpc()
            pending["receipt"]["disposition"] = "EFFECT_FINAL"
            with self.assertRaises(commerce.Refused):
                self.rig.b.receive(self.p.op, pending)
            self.assertEqual(self.phase(), ("IN_FLIGHT", 1))
            self.assertEqual(self.rig.b.remaining, 2)

        def test_12_negative_control_trusted_owner_can_lie_about_standing(self):
            self.admit()
            self.operator("CLOSED")
            self.operator("bypass")
            # The intentionally faulty owner signs an authentic record of
            # an unauthorized effect. Only the separate observer catches it.
            self.delivery("EFFECT_FINAL")
            self.assertEqual(self.check_inventory(1, 2), 1)
            self.assertEqual(self.rig.b.remaining, 2)

            with self.assertRaisesRegex(AssertionError, "unauthorized allocation"):
                self.audit_effects({1: "OPEN", 2: "CLOSED"})

        def test_13_orphan_cannot_manufacture_success_or_nonuse(self):
            self.operator("orphan")
            self.operator("noop")
            self.assertEqual(self.rpc(self.cmd), (500, {}))
            self.assertEqual(self.rpc(self.rig.close()), (500, {}))
            self.assertEqual(self.check_inventory(1), 0)
            self.observe(self.rpc(), "PENDING")
            self.assertEqual(self.rig.b.remaining, 2)

        def test_14_worker_reply_lost_before_broker_observes_it(self):
            self.admit()
            # The network delivered a valid reply. Lose it before reconciliation.
            self.assertEqual(self.worker()["code"], 200)
            self.assertEqual(self.phase(), ("IN_FLIGHT", 1))
            self.assertEqual(self.rig.b.remaining, 2)
            self.assertEqual(self.check_inventory(1), 1)
            self.assertFalse(self.worker()["sent"])
            self.observe(self.rpc(), "EFFECT_FINAL")
            self.assertEqual(self.phase(), ("ACKED", 1))
            self.assertEqual(self.check_inventory(1), 1)

        def test_15_competing_workers_claim_only_once(self):
            self.admit()
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(lambda _: self.worker(), range(2)))
            delivered = [r for r in results if r["sent"]]
            self.assertEqual(len(delivered), 1)
            self.assertEqual(self.phase(), ("IN_FLIGHT", 1))
            self.observe((delivered[0]["code"], delivered[0]["item"]), "EFFECT_FINAL")
            self.assertEqual(self.check_inventory(1), 1)

        def test_16_restored_queue_cannot_outlive_owner_fence(self):
            self.admit()
            with closing(sqlite3.connect(self.up / "snapshot.db")) as snap:
                self.db.backup(snap)
                close = self.rig.close()
                fence = self.observe(self.rpc(close), "FENCED_UNUSED")
                self.db.execute("DELETE FROM job")
                snap.backup(self.db)  # stale worker copy with obsolete lease permission
            self.assertEqual(self.phase(), ("READY", 0))
            self.assertEqual(self.delivery("FENCED_UNUSED"), fence)
            self.assertEqual(self.check_inventory(0), 1)
            self.assertEqual(self.rig.b.remaining, 2)  # the other two owners remain open

        def test_17_restored_sender_cannot_assume_its_lease(self):
            self.admit()
            with closing(sqlite3.connect(self.up / "snapshot.db")) as snap:
                self.db.backup(snap)
                self.db.execute("DELETE FROM job")
                snap.backup(self.db)
            for lease in (None, 2):  # unavailable, then superseded
                self.current_writer = lease
                self.assertFalse(self.worker()["sent"])
                self.assertEqual(self.phase(), ("READY", 0))
                self.assertEqual(self.check_inventory(0), 0)
                self.assertEqual(self.rig.b.remaining, 2)

        def die_between_handoff_and_send(self):
            """TS-Q18. Kill the worker after its durable handoff. Return an older queue copy."""
            self.admit()
            copy = sqlite3.connect(self.up / "snapshot.db")
            self.addCleanup(copy.close)
            self.db.backup(copy)
            proc = subprocess.Popen([sys.executable, "-B", str(LAB / "worker.py")], cwd=self.up,
                                    text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            try:
                proc.stdin.write(json.dumps(dict(access=self.access, port=self.port, action=self.p.cid,
                                                 writer=self.current_writer, pause=True)) + "\n")
                proc.stdin.flush()
                self.assertEqual(line(proc), "LEASED")
                proc.kill()
                proc.wait(timeout=5)
            finally:
                stop(proc)
            # IN_FLIGHT looks the same as after a lost reply. Only the owner can tell.
            self.assertEqual(self.phase(), ("IN_FLIGHT", 1))
            self.assertFalse(self.worker()["sent"])
            self.assertEqual(self.check_inventory(0), 0)
            self.observe(self.rpc(), "PENDING")
            self.assertEqual(self.rig.b.remaining, 2)
            return copy

        def test_18a_killed_before_send_then_one_effect(self):
            copy = self.die_between_handoff_and_send()
            item = self.observe(self.rpc(self.cmd), "EFFECT_FINAL")
            self.assertEqual(self.phase(), ("ACKED", 1))
            copy.backup(self.db)  # a restored copy still shows the job as never sent
            self.assertEqual(self.phase(), ("READY", 0))
            self.assertEqual(self.delivery("EFFECT_FINAL"), item)
            self.assertEqual(self.check_inventory(1), 1)
            self.assertEqual(self.rig.b.remaining, 2)

        def test_18b_killed_before_send_and_room_closed(self):
            copy = self.die_between_handoff_and_send()
            self.operator("CLOSED")
            self.observe(self.rpc(self.cmd), "PENDING")
            self.assertEqual(self.check_inventory(0), 0)
            fence = self.observe(self.rpc(self.rig.close()), "FENCED_UNUSED")
            copy.backup(self.db)
            self.operator("OPEN")
            self.assertEqual(self.delivery("FENCED_UNUSED"), fence)
            self.assertEqual(self.check_inventory(0), 1)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Downstream)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return result.wasSuccessful() and result.testsRun == 19 and not result.skipped


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", required=True, type=Path)
    sys.exit(0 if run(parser.parse_args().sdk.resolve()) else 1)
