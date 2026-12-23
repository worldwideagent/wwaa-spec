"""Single-machine tests for exchange.py: positive controls, refused forgeries, and residual limits.

Run with: python -B composition/downstream/test_exchange.py --sdk /path/to/sdk
NOTE: Running all roles on one host tests protocol/script behavior only; it never proves
administrative independence between operators.
"""
import argparse
from contextlib import closing
from hashlib import sha256
from http.client import HTTPConnection
import json
from pathlib import Path
import secrets
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

LAB = Path(__file__).resolve().parent
EXCHANGE = LAB / "exchange.py"
RECEIVER = LAB / "receiver.mjs"


def wire(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def fp(pem):
    return sha256(pem.encode("ascii")).hexdigest()


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-B", str(EXCHANGE), *map(str, args)],
        capture_output=True, text=True, timeout=30, check=False,
    )


def run_suite(sdk):
    sys.path[:0] = [str(sdk), str(sdk / "tests"), str(LAB)]
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    from wwaa_core import commerce
    from wwaa_core.canonical import b64
    import exchange as ex

    def make_keypair():
        priv = Ed25519PrivateKey.generate()
        pub = priv.public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo).decode("ascii")
        return priv, pub

    def sign_obj(priv, domain, body):
        return b64(priv.sign((domain + "\0" + wire(body)).encode("ascii")))

    def fabricate_response(challenge_path, priv, pub, *, schedule=None, bad_program=False, bad_challenge_digest=None):
        raw_challenge = challenge_path.read_bytes()
        challenge = json.loads(raw_challenge)
        sched = challenge["schedule"] if schedule is None else schedule
        plan = commerce.Purchase.load(wire(challenge["plan"]).encode("ascii"))
        owner = next(o for o in plan.owners if o.role == "INVENTORY")
        signer = lambda msg: b64(priv.sign(msg))

        def stmt_pkg(state, ver):
            pkg = commerce.statement(plan, owner, state, ver, 5)
            pkg["receipt"] = commerce.signed(pkg["receipt"], commerce.RECEIPT, signer)
            return pkg

        pending = stmt_pkg("PENDING", 0)
        final = stmt_pkg("EFFECT_FINAL", 1)
        steps = ex.expected_steps(sched)
        receipts = [final if s["results"] else pending for s in steps]
        obs = [
            {
                "step": s["step"],
                "room": s["room"],
                "revision": s["revision"],
                "decision": s["decision"],
                "decisions": s["decisions"],
                "allocations": s["allocations"],
                "results": s["results"],
                "receipt_digest": sha256(wire(pkg).encode("ascii")).hexdigest(),
            }
            for pkg, s in zip(receipts, steps)
        ]
        progs = ex.program_metadata(include_receiver=True)
        if bad_program:
            progs["receiver.mjs"] = "0" * 64
        report = {
            "schema": ex.REPORT_DOMAIN,
            "challenge_digest": bad_challenge_digest or sha256(raw_challenge).hexdigest(),
            "owner_fingerprint": fp(pub),
            "schedule": sched,
            "observations": obs,
            "programs": progs,
            "scope": ex.SCOPE,
        }
        return {
            "owner": pub,
            "receipts": receipts,
            "report": report,
            "report_signature": sign_obj(priv, ex.REPORT_DOMAIN, report),
        }

    def fabricate_attestation(challenge_path, obs_priv, obs_pub, final_pkg, *, challenge_digest=None, result_digest=None):
        raw_challenge = challenge_path.read_bytes()
        challenge = json.loads(raw_challenge)
        sched = challenge["schedule"]
        steps = ex.expected_steps(sched)
        unsigned_receipt = {k: v for k, v in final_pkg["receipt"].items() if k != "signature"}
        computed_res_digest = sha256(
            wire({"receipt": unsigned_receipt, "proof": final_pkg["proof"]}).encode("ascii")
        ).hexdigest()
        res_digest = result_digest or computed_res_digest
        obs = [
            {
                "step": s["step"],
                "room": s["room"],
                "revision": s["revision"],
                "decision": s["decision"],
                "decisions": s["decisions"],
                "allocations": s["allocations"],
                "allocated_revisions": [s["open_revision"]] if s["allocations"] else [],
                "results": s["results"],
                "result_digest": res_digest if s["results"] else None,
            }
            for s in steps
        ]
        att = {
            "schema": ex.OBSERVER_DOMAIN,
            "challenge_digest": challenge_digest or sha256(raw_challenge).hexdigest(),
            "observer_fingerprint": fp(obs_pub),
            "schedule": sched,
            "initial": {"room": "OPEN", "revision": 1, "decisions": 0, "allocations": 0, "results": 0},
            "observations": obs,
            "observed_result_digest": res_digest,
            "programs": ex.program_metadata(include_receiver=False),
            "scope": ex.SCOPE,
        }
        return {
            "observer": obs_pub,
            "attestation": att,
            "attestation_signature": sign_obj(obs_priv, ex.OBSERVER_DOMAIN, att),
        }

    class ExchangeTests(unittest.TestCase):
        def setUp(self):
            self.tmp = TemporaryDirectory()
            self.addCleanup(self.tmp.cleanup)
            self.root = Path(self.tmp.name)

        def issue_challenge(self, name="challenge.json"):
            path = self.root / name
            proc = run_cli("issue", path, "--sdk", sdk)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            return path, proc.stdout.strip()

        def progress(self, process, word):
            # Some Node versions print a warning about their SQLite module first.
            for line in process.stderr:
                if line.startswith(word):
                    return line
            self.fail(f"{word} did not appear")

        def run_three_party(self, challenge_path, resp_name="response.json", att_name="attestation.json"):
            db_path = self.root / f"shared_{resp_name}.db"
            resp_path = self.root / resp_name
            att_path = self.root / att_name
            schedule = json.loads(challenge_path.read_text("ascii"))["schedule"]
            op = subprocess.Popen(
                [sys.executable, "-B", str(EXCHANGE), "operate", str(challenge_path), str(resp_path),
                 "--db", str(db_path), "--step-pause"],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            ob = subprocess.Popen(
                [sys.executable, "-B", str(EXCHANGE), "observe", str(challenge_path), str(db_path),
                 str(att_path), "--step-pause"],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            try:
                for step in range(len(schedule) + 1):
                    ready = self.progress(op, "READY")
                    self.assertIn(f"READY step={step}/{len(schedule)}", ready)
                    ob.stdin.write("\n")
                    ob.stdin.flush()
                    observed = self.progress(ob, "OBSERVED")
                    self.assertIn(f"OBSERVED step={step}/{len(schedule)}", observed)
                    if step == len(schedule):
                        ob.stdin.close()
                        self.assertEqual(ob.wait(timeout=15), 0, ob.stderr.read())
                    op.stdin.write("\n")
                    op.stdin.flush()
                op.stdin.close()
                self.assertEqual(op.wait(timeout=15), 0, op.stderr.read())
                op_pin = op.stdout.read().strip()
                obs_pin = ob.stdout.read().strip()
                return resp_path, op_pin, att_path, obs_pin, db_path
            finally:
                for p in (op, ob):
                    if p.poll() is None:
                        p.kill()
                        p.wait()
                    for s in (p.stdin, p.stdout, p.stderr):
                        if s and not s.closed:
                            s.close()

        def test_01_two_party_round_trip_and_random_schedule(self):
            c1, d1 = self.issue_challenge("c1.json")
            c2, d2 = self.issue_challenge("c2.json")
            self.assertNotEqual(d1, d2)
            # Draw several schedules to verify issuer randomness (not fixed 4-step schedule).
            schedules = {tuple(ex.draw_schedule()) for _ in range(12)}
            self.assertGreater(len(schedules), 1)

            resp = self.root / "r1.json"
            op = run_cli("operate", c1, resp)
            self.assertEqual(op.returncode, 0, op.stderr)
            pin = op.stdout.strip()
            self.assertEqual(len(pin), 64)

            ver = run_cli("verify", c1, resp, "--sdk", sdk, "--fingerprint", pin)
            self.assertEqual(ver.returncode, 0, ver.stderr)
            self.assertIn("NO independent observer", ver.stdout)
            self.assertIn("Does NOT prove", ver.stdout)

        def test_02_three_party_round_trip_and_key_isolation(self):
            c1, _ = self.issue_challenge("c1.json")
            resp, op_pin, att, obs_pin, db_path = self.run_three_party(c1)
            self.assertNotEqual(op_pin, obs_pin)
            # Operator private key and enrollment token must never be created next to shared DB.
            self.assertFalse((db_path.parent / "owner.pem").exists())
            self.assertFalse((db_path.parent / "enrollment.json").exists())

            ver = run_cli(
                "verify", c1, resp, "--sdk", sdk, "--fingerprint", op_pin,
                "--attestation", att, "--observer-fingerprint", obs_pin,
            )
            self.assertEqual(ver.returncode, 0, ver.stderr)
            self.assertIn("with observer attestation", ver.stdout)
            self.assertIn("Does NOT prove separate hosts", ver.stdout)

        def test_03_refused_tampered_observations_in_signed_report(self):
            c1, _ = self.issue_challenge()
            resp = self.root / "r.json"
            pin = run_cli("operate", c1, resp).stdout.strip()
            obj = json.loads(resp.read_text("ascii"))
            obj["report"]["observations"][0]["decision"] = "PRESERVED"
            bad = self.root / "bad_obs.json"
            bad.write_bytes(wire(obj).encode("ascii"))
            self.assertNotEqual(run_cli("verify", c1, bad, "--sdk", sdk, "--fingerprint", pin).returncode, 0)

        def test_04_refused_unsigned_or_reassembled_response_without_operator_report_sig(self):
            c1, _ = self.issue_challenge()
            resp = self.root / "r.json"
            pin = run_cli("operate", c1, resp).stdout.strip()
            obj = json.loads(resp.read_text("ascii"))
            # Attacker tries to sign report with another key while reusing operator's real receipts.
            other_priv, _ = make_keypair()
            obj["report_signature"] = sign_obj(other_priv, ex.REPORT_DOMAIN, obj["report"])
            bad = self.root / "bad_sig.json"
            bad.write_bytes(wire(obj).encode("ascii"))
            self.assertNotEqual(run_cli("verify", c1, bad, "--sdk", sdk, "--fingerprint", pin).returncode, 0)

        def test_05_refused_wrong_or_static_schedule(self):
            c1, _ = self.issue_challenge()
            priv, pub = make_keypair()
            bad = self.root / "static_sched.json"
            bad.write_bytes(wire(
                fabricate_response(c1, priv, pub, schedule=["CLOSED", "GAP", "OPEN", "CLOSED"])
            ).encode("ascii"))
            self.assertNotEqual(run_cli("verify", c1, bad, "--sdk", sdk, "--fingerprint", fp(pub)).returncode, 0)

        def test_06_refused_replayed_response_across_challenges(self):
            c1, _ = self.issue_challenge("c1.json")
            c2, _ = self.issue_challenge("c2.json")
            resp = self.root / "r1.json"
            pin = run_cli("operate", c1, resp).stdout.strip()
            self.assertNotEqual(run_cli("verify", c2, resp, "--sdk", sdk, "--fingerprint", pin).returncode, 0)

        def test_07_refused_swapped_receipt_order(self):
            c1, _ = self.issue_challenge()
            resp = self.root / "r.json"
            pin = run_cli("operate", c1, resp).stdout.strip()
            obj = json.loads(resp.read_text("ascii"))
            obj["receipts"][0], obj["receipts"][-1] = obj["receipts"][-1], obj["receipts"][0]
            bad = self.root / "swapped.json"
            bad.write_bytes(wire(obj).encode("ascii"))
            self.assertNotEqual(run_cli("verify", c1, bad, "--sdk", sdk, "--fingerprint", pin).returncode, 0)

        def test_08_refused_program_checksum_mismatch(self):
            c1, _ = self.issue_challenge()
            priv, pub = make_keypair()
            bad = self.root / "bad_prog.json"
            bad.write_bytes(wire(fabricate_response(c1, priv, pub, bad_program=True)).encode("ascii"))
            self.assertNotEqual(run_cli("verify", c1, bad, "--sdk", sdk, "--fingerprint", fp(pub)).returncode, 0)

        def test_09_refused_wrong_operator_fingerprint(self):
            c1, _ = self.issue_challenge()
            resp = self.root / "r.json"
            run_cli("operate", c1, resp)
            self.assertNotEqual(run_cli("verify", c1, resp, "--sdk", sdk, "--fingerprint", "0" * 64).returncode, 0)

        def test_10_observer_refuses_no_receiver_no_database(self):
            c1, _ = self.issue_challenge()
            missing_db = self.root / "does_not_exist.db"
            att = self.root / "att.json"
            proc = run_cli("observe", c1, missing_db, att)
            self.assertNotEqual(proc.returncode, 0)
            self.assertFalse(att.exists())

        def test_11_observer_refuses_skipped_refusal_and_hold_status_only_forgery(self):
            c1, _ = self.issue_challenge()
            challenge = json.loads(c1.read_text("ascii"))
            db_path = self.root / "skip.db"
            att = self.root / "att_skip.json"
            with TemporaryDirectory() as ws:
                root = Path(ws)
                access = secrets.token_hex(16)
                (root / "enrollment.json").write_bytes(
                    wire(dict(guest=challenge["guest"], plan=challenge["plan"], access=access)).encode("ascii")
                )
                env = dict(**__import__("os").environ, INVENTORY_DB=str(db_path))
                child = subprocess.Popen(
                    ["node", str(RECEIVER)], cwd=root, env=env,
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                )
                try:
                    hello = json.loads(child.stdout.readline())
                    # Forgery: skip CLOSED/GAP entirely, just GET /status then POST /command on OPEN rev 1.
                    with closing(HTTPConnection("127.0.0.1", hello["port"], timeout=5)) as conn:
                        conn.request("GET", "/status", headers={"Authorization": "Bearer " + access})
                        self.assertEqual(conn.getresponse().status, 200)
                    with closing(HTTPConnection("127.0.0.1", hello["port"], timeout=5)) as conn:
                        conn.request("POST", "/command", wire(challenge["command"]),
                                     headers={"Authorization": "Bearer " + access})
                        self.assertEqual(conn.getresponse().status, 200)
                    # Observer inspects DB and refuses immediately.
                    ob = run_cli("observe", c1, db_path, att)
                    self.assertNotEqual(ob.returncode, 0)
                    self.assertFalse(att.exists())
                finally:
                    ex.stop_child(child)

        def test_12_observer_refuses_wrong_step_order(self):
            c1, _ = self.issue_challenge()
            challenge = json.loads(c1.read_text("ascii"))
            db_path = self.root / "order.db"
            att = self.root / "att_order.json"
            wrong_first = "GAP" if challenge["schedule"][0] == "CLOSED" else "CLOSED"
            with TemporaryDirectory() as ws:
                root = Path(ws)
                access = secrets.token_hex(16)
                (root / "enrollment.json").write_bytes(
                    wire(dict(guest=challenge["guest"], plan=challenge["plan"], access=access)).encode("ascii")
                )
                env = dict(**__import__("os").environ, INVENTORY_DB=str(db_path))
                child = subprocess.Popen(
                    ["node", str(RECEIVER)], cwd=root, env=env,
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                )
                ob = subprocess.Popen(
                    [sys.executable, "-B", str(EXCHANGE), "observe", str(c1), str(db_path), str(att), "--step-pause"],
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                )
                try:
                    hello = json.loads(child.stdout.readline())
                    # Initial state OK
                    ob.stdin.write("\n")
                    ob.stdin.flush()
                    self.assertIn("OBSERVED step=0/", ob.stderr.readline())
                    # Step 0 uses wrong state
                    print(wrong_first, file=child.stdin, flush=True)
                    child.stdout.readline()
                    with closing(HTTPConnection("127.0.0.1", hello["port"], timeout=5)) as conn:
                        conn.request("POST", "/command", wire(challenge["command"]),
                                     headers={"Authorization": "Bearer " + access})
                        self.assertEqual(conn.getresponse().status, 200)
                    ob.stdin.write("\n")
                    ob.stdin.close()
                    self.assertNotEqual(ob.wait(timeout=10), 0)
                    self.assertFalse(att.exists())
                finally:
                    ex.stop_child(child)
                    if ob.poll() is None:
                        ob.kill()
                        ob.wait()
                    for s in (ob.stdin, ob.stdout, ob.stderr):
                        if s and not s.closed:
                            s.close()

        def test_13_observer_refuses_bypass_unauthorized_allocation_while_closed(self):
            c1, _ = self.issue_challenge()
            challenge = json.loads(c1.read_text("ascii"))
            db_path = self.root / "bypass.db"
            att = self.root / "att_bypass.json"
            with TemporaryDirectory() as ws:
                root = Path(ws)
                access = secrets.token_hex(16)
                (root / "enrollment.json").write_bytes(
                    wire(dict(guest=challenge["guest"], plan=challenge["plan"], access=access)).encode("ascii")
                )
                env = dict(**__import__("os").environ, INVENTORY_DB=str(db_path))
                child = subprocess.Popen(
                    ["node", str(RECEIVER)], cwd=root, env=env,
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                )
                ob = subprocess.Popen(
                    [sys.executable, "-B", str(EXCHANGE), "observe", str(c1), str(db_path), str(att), "--step-pause"],
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                )
                try:
                    hello = json.loads(child.stdout.readline())
                    ob.stdin.write("\n")
                    ob.stdin.flush()
                    self.assertIn("OBSERVED step=0/", ob.stderr.readline())
                    # Match expected first state (CLOSED or GAP), but enable TS-Q12 bypass fault!
                    first_state = challenge["schedule"][0]
                    print(first_state, file=child.stdin, flush=True)
                    child.stdout.readline()
                    print("bypass", file=child.stdin, flush=True)
                    child.stdout.readline()
                    with closing(HTTPConnection("127.0.0.1", hello["port"], timeout=5)) as conn:
                        conn.request("POST", "/command", wire(challenge["command"]),
                                     headers={"Authorization": "Bearer " + access})
                        self.assertEqual(conn.getresponse().status, 200)
                    ob.stdin.write("\n")
                    ob.stdin.close()
                    self.assertNotEqual(ob.wait(timeout=10), 0)
                    self.assertIn("unauthorized allocation", ob.stderr.read())
                    self.assertFalse(att.exists())
                finally:
                    ex.stop_child(child)
                    if ob.poll() is None:
                        ob.kill()
                        ob.wait()
                    for s in (ob.stdin, ob.stdout, ob.stderr):
                        if s and not s.closed:
                            s.close()

        def test_14_refused_same_key_self_attestation(self):
            c1, _ = self.issue_challenge()
            priv, pub = make_keypair()
            resp_obj = fabricate_response(c1, priv, pub)
            att_obj = fabricate_attestation(c1, priv, pub, resp_obj["receipts"][-1])
            rp, ap = self.root / "r.json", self.root / "a.json"
            rp.write_bytes(wire(resp_obj).encode("ascii"))
            ap.write_bytes(wire(att_obj).encode("ascii"))
            pin = fp(pub)
            proc = run_cli(
                "verify", c1, rp, "--sdk", sdk, "--fingerprint", pin,
                "--attestation", ap, "--observer-fingerprint", pin,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("must differ", proc.stderr)

        def test_15_refused_observer_attestation_replay_mismatch_and_tamper(self):
            c1, _ = self.issue_challenge("c1.json")
            c2, _ = self.issue_challenge("c2.json")
            r1, op1, a1, ob1, _ = self.run_three_party(c1, "r1.json", "a1.json")
            r2, op2, a2, ob2, _ = self.run_three_party(c2, "r2.json", "a2.json")

            # Replayed attestation from c1 used with c2/r2 -> refused.
            self.assertNotEqual(
                run_cli("verify", c2, r2, "--sdk", sdk, "--fingerprint", op2,
                        "--attestation", a1, "--observer-fingerprint", ob1).returncode, 0,
            )
            # Wrong observer fingerprint -> refused.
            self.assertNotEqual(
                run_cli("verify", c1, r1, "--sdk", sdk, "--fingerprint", op1,
                        "--attestation", a1, "--observer-fingerprint", "0" * 64).returncode, 0,
            )
            # Missing --observer-fingerprint -> refused.
            self.assertNotEqual(
                run_cli("verify", c1, r1, "--sdk", sdk, "--fingerprint", op1, "--attestation", a1).returncode, 0,
            )
            # Tampered observer attestation -> refused.
            tampered = json.loads(a1.read_text("ascii"))
            tampered["attestation"]["observations"][0]["allocations"] = 1
            a_bad = self.root / "a_tampered.json"
            a_bad.write_bytes(wire(tampered).encode("ascii"))
            self.assertNotEqual(
                run_cli("verify", c1, r1, "--sdk", sdk, "--fingerprint", op1,
                        "--attestation", a_bad, "--observer-fingerprint", ob1).returncode, 0,
            )
            # Observer observed_result_digest mismatched with operator receipt -> refused.
            obs_priv, obs_pub = make_keypair()
            r1_obj = json.loads(r1.read_text("ascii"))
            a_mismatch = self.root / "a_mismatch.json"
            a_mismatch.write_bytes(wire(
                fabricate_attestation(c1, obs_priv, obs_pub, r1_obj["receipts"][-1], result_digest="f" * 64)
            ).encode("ascii"))
            self.assertNotEqual(
                run_cli("verify", c1, r1, "--sdk", sdk, "--fingerprint", op1,
                        "--attestation", a_mismatch, "--observer-fingerprint", fp(obs_pub)).returncode, 0,
            )

        def test_16_residual_forgeries_that_still_pass_are_explicit(self):
            # Residual A (2-party): dishonest operator holding pinned key can fabricate without receiver or DB.
            c1, _ = self.issue_challenge()
            op_priv, op_pub = make_keypair()
            resp_obj = fabricate_response(c1, op_priv, op_pub)
            rp = self.root / "fab_2party.json"
            rp.write_bytes(wire(resp_obj).encode("ascii"))
            v2 = run_cli("verify", c1, rp, "--sdk", sdk, "--fingerprint", fp(op_pub))
            self.assertEqual(v2.returncode, 0, v2.stderr)
            self.assertIn("NO independent observer", v2.stdout)

            # Residual B (3-party collusion / single host with 2 keys): colluding operator+observer
            # can fabricate both response and attestation without receiver or DB.
            obs_priv, obs_pub = make_keypair()
            att_obj = fabricate_attestation(c1, obs_priv, obs_pub, resp_obj["receipts"][-1])
            ap = self.root / "fab_3party_att.json"
            ap.write_bytes(wire(att_obj).encode("ascii"))
            v3 = run_cli(
                "verify", c1, rp, "--sdk", sdk, "--fingerprint", fp(op_pub),
                "--attestation", ap, "--observer-fingerprint", fp(obs_pub),
            )
            self.assertEqual(v3.returncode, 0, v3.stderr)
            self.assertIn("Does NOT prove separate hosts, non-collusion", v3.stdout)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ExchangeTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return result.wasSuccessful() and result.testsRun == 16 and not result.skipped


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", required=True, type=Path)
    sys.exit(0 if run_suite(parser.parse_args().sdk.resolve()) else 1)
