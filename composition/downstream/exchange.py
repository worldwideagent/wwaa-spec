"""Disposable two- or three-party CORE-102 check. See EXCHANGE.md for trust limits."""
import argparse
from contextlib import closing
from dataclasses import asdict, replace
from hashlib import sha256, shake_256
from http.client import HTTPConnection
import json
import os
from pathlib import Path
import platform
import re
import secrets
import sqlite3
from subprocess import PIPE, Popen, run as run_proc, TimeoutExpired
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve()
NODE = HERE.with_name("receiver.mjs")
PROFILE = "WWAP-COMMERCE-CLOSE/1.0"
REPORT_DOMAIN = "WWAP-EXCHANGE-REPORT/1.0"
OBSERVER_DOMAIN = "WWAP-EXCHANGE-OBSERVER/1.0"
SCOPE = "synthetic-disposable-test"
STATES = ("CLOSED", "GAP", "OPEN")
OUTCOME = {"OPEN": "PRESERVED", "CLOSED": "DEFEATED", "GAP": "UNRESOLVED"}
MAX_BYTES = 131072

NODE_SIGN = (
    "const fs=require('node:fs'),c=require('node:crypto');"
    "const k=c.createPrivateKey(fs.readFileSync(process.argv[1]));"
    "const d=fs.readFileSync(0);"
    "process.stdout.write(c.sign(null,d,k).toString('base64url'));"
)
NODE_KEYGEN = (
    "const fs=require('node:fs'),c=require('node:crypto');"
    "const p=c.generateKeyPairSync('ed25519');"
    "fs.writeFileSync(process.argv[1],p.privateKey.export({type:'pkcs8',format:'pem'}),{mode:0o600,flag:'wx'});"
    "process.stdout.write(p.publicKey.export({type:'spki',format:'pem'}));"
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def wire(value):
    # Exact compact fixture encoding. All identifiers and keys here are ASCII.
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def read(path, fields):
    with path.open("rb") as f:
        raw = f.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, "oversize input")
    obj = json.loads(raw)
    require(isinstance(obj, dict) and set(obj) == set(fields), "wrong fields")
    require(raw == wire(obj).encode("ascii"), "expected original compact JSON")
    return obj, sha256(raw).hexdigest()


def write(path, value):
    raw = wire(value).encode("ascii")
    with path.open("xb") as f:
        f.write(raw)
    return sha256(raw).hexdigest()


def fingerprint(pub):
    require(type(pub) is str and pub.startswith("-----BEGIN PUBLIC KEY-----"), "expected public key")
    return sha256(pub.encode("ascii")).hexdigest()


def normalized_sha256(path):
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def node_version():
    proc = run_proc(["node", "-v"], capture_output=True, text=True, timeout=10, check=True)
    return proc.stdout.strip()


def program_metadata(include_receiver):
    info = {
        "exchange.py": normalized_sha256(HERE),
        "node": node_version(),
        "python": platform.python_version(),
    }
    if include_receiver:
        info["receiver.mjs"] = normalized_sha256(NODE)
    return info


def action_digest(plan):
    msg = (PROFILE + "/ACTION\0" + wire(plan)).encode("ascii")
    return shake_256(msg).hexdigest(32)


def draw_schedule():
    rng = secrets.SystemRandom()
    while True:
        pre = [rng.choice(("CLOSED", "GAP")) for _ in range(rng.randint(3, 5))]
        if "CLOSED" in pre and "GAP" in pre:
            break
    while True:
        post = [rng.choice(STATES) for _ in range(rng.randint(2, 3))]
        if "CLOSED" in post:
            break
    return pre + ["OPEN"] + post


def check_schedule(schedule):
    require(type(schedule) is list and 4 <= len(schedule) <= 10, "invalid schedule length")
    require(all(type(s) is str and s in STATES for s in schedule), "invalid room state in schedule")
    require("OPEN" in schedule, "schedule must include OPEN")
    first_open = schedule.index("OPEN")
    pre, post = schedule[:first_open], schedule[first_open + 1:]
    require("CLOSED" in pre and "GAP" in pre, "schedule must test CLOSED and GAP before OPEN")
    require("CLOSED" in post, "schedule must test CLOSED after OPEN")
    return first_open


def expected_steps(schedule):
    rows = []
    committed = False
    decisions = 0
    open_rev = None
    for idx, state in enumerate(schedule):
        rev = idx + 2
        if not committed:
            decision = OUTCOME[state]
            decisions += 1
            if state == "OPEN":
                committed = True
                open_rev = rev
        else:
            decision = None
        rows.append({
            "step": idx,
            "room": state,
            "revision": rev,
            "decision": decision,
            "decisions": decisions,
            "allocations": 1 if committed else 0,
            "results": 1 if committed else 0,
            "open_revision": open_rev,
        })
    return rows


def check_challenge_shape(data):
    fingerprint(data["guest"])
    plan = data["plan"]
    cmd = data["command"]
    require(isinstance(plan, dict) and isinstance(cmd, dict), "malformed challenge")
    require(plan.get("asset") == "TEST" and cmd.get("kind") == "EXECUTE", "expected synthetic execution")
    require(isinstance(plan.get("intent"), dict) and plan["intent"].get("provider") == "hotel-A"
            and plan["intent"].get("operation_id") == "A", "outside synthetic fixture")
    require(re.fullmatch("[0-9a-f]{64}", str(plan.get("quote_digest", ""))), "wrong nonce format")
    require(cmd.get("action_intent_digest") == action_digest(plan), "command action digest mismatch")
    owners = plan.get("owners")
    require(type(owners) is list, "missing owners")
    inv = [o for o in owners if isinstance(o, dict) and o.get("role") == "INVENTORY"]
    require(len(inv) == 1 and type(inv[0].get("key")) is str, "expected single inventory owner")
    check_schedule(data["schedule"])
    return inv[0]


def node_sign(key_path, domain, body):
    msg = (domain + "\0" + wire(body)).encode("ascii")
    proc = run_proc(["node", "-e", NODE_SIGN, str(key_path)], input=msg, capture_output=True, timeout=10)
    require(proc.returncode == 0, "node signing failed")
    return proc.stdout.decode("ascii")


def node_keygen(key_path):
    proc = run_proc(["node", "-e", NODE_KEYGEN, str(key_path)], capture_output=True, timeout=10)
    require(proc.returncode == 0, "node keygen failed")
    return proc.stdout.decode("ascii")


def stop_child(child):
    if child.poll() is None:
        try:
            if child.stdin and not child.stdin.closed:
                child.stdin.close()
        except OSError:
            pass
        try:
            child.wait(timeout=5)
        except TimeoutExpired:
            child.terminate()
            try:
                child.wait(timeout=5)
            except TimeoutExpired:
                child.kill()
                child.wait()
    for stream in (child.stdin, child.stdout):
        if stream and not stream.closed:
            try:
                stream.close()
            except OSError:
                pass


def pause_for_step(step_pause, label=None):
    if not step_pause:
        return
    if label is not None:
        print(label, file=sys.stderr, flush=True)
    line = sys.stdin.readline()
    require(line != "", "step pause closed early")


def read_snapshot(db_path):
    require(db_path.is_file(), "database file not found")
    url = db_path.resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(url, uri=True, timeout=5)) as db:
        db.execute("BEGIN")  # one state for all four tables
        room = db.execute("SELECT state, revision FROM room").fetchall()
        require(len(room) == 1, "unexpected room table rows")
        decisions = db.execute("SELECT action, revision, outcome FROM decisions ORDER BY rowid").fetchall()
        allocated = db.execute("SELECT action, slot, revision FROM allocated ORDER BY rowid").fetchall()
        result = db.execute("SELECT id, item FROM result ORDER BY id").fetchall()
    return room[0], decisions, allocated, result


def operate(data, challenge_digest, output, db_override=None, step_pause=False):
    check_challenge_shape(data)
    schedule = data["schedule"]
    expected = expected_steps(schedule)
    access = secrets.token_hex(32)
    packages, observations = [], []
    with TemporaryDirectory() as workspace:
        root = Path(workspace)
        write(root / "enrollment.json", dict(guest=data["guest"], plan=data["plan"], access=access))
        env = os.environ.copy()
        if db_override is not None:
            db_path = db_override.resolve()
            require(not db_path.exists(), "database path already exists")
            db_path.parent.mkdir(parents=True, exist_ok=True)
        else:
            db_path = root / "inventory.db"
        env["INVENTORY_DB"] = str(db_path)
        child = Popen(["node", str(NODE)], cwd=root, env=env, stdin=PIPE, stdout=PIPE, text=True)
        try:
            hello_line = child.stdout.readline()
            require(bool(hello_line), "receiver failed to start")
            hello = json.loads(hello_line)
            pause_for_step(step_pause, f"READY step=0/{len(schedule)} state=INITIAL")
            for idx, state in enumerate(schedule):
                print(state, file=child.stdin, flush=True)
                changed = child.stdout.readline()
                require(bool(changed) and json.loads(changed)["state"] == state, "room change failed")
                with closing(HTTPConnection("127.0.0.1", hello["port"], timeout=5)) as client:
                    client.request("POST", "/command", wire(data["command"]),
                                   headers={"Authorization": "Bearer " + access})
                    reply = client.getresponse()
                    require(reply.status == 200, "receiver rejected command")
                    pkg = json.loads(reply.read())
                    packages.append(pkg)
                (room, rev), decisions, allocated, result = read_snapshot(db_path)
                step_dec = [o for _, r, o in decisions if r == rev]
                require(len(step_dec) <= 1, "multiple decisions for revision")
                observations.append({
                    "step": idx,
                    "room": room,
                    "revision": rev,
                    "decision": step_dec[0] if step_dec else None,
                    "decisions": len(decisions),
                    "allocations": len(allocated),
                    "results": len(result),
                    "receipt_digest": sha256(wire(pkg).encode("ascii")).hexdigest(),
                })
                pause_for_step(step_pause, f"READY step={idx + 1}/{len(schedule)} state={state}")
            child.stdin.close()
            require(child.wait(timeout=10) == 0, "receiver failed")
        finally:
            stop_child(child)
        for obs, exp in zip(observations, expected):
            for field in ("step", "room", "revision", "decision", "decisions", "allocations", "results"):
                require(obs[field] == exp[field], f"unexpected local history at step {exp['step']}")
        owner_fp = fingerprint(hello["pub"])
        report = {
            "schema": REPORT_DOMAIN,
            "challenge_digest": challenge_digest,
            "owner_fingerprint": owner_fp,
            "schedule": schedule,
            "observations": observations,
            "programs": program_metadata(include_receiver=True),
            "scope": SCOPE,
        }
        sig = node_sign(root / "owner.pem", REPORT_DOMAIN, report)
    write(output, dict(owner=hello["pub"], receipts=packages, report=report, report_signature=sig))
    print(owner_fp)


def observe(data, challenge_digest, db_path, output, step_pause=False):
    inv_owner = check_challenge_shape(data)
    schedule = data["schedule"]
    expected = expected_steps(schedule)
    expected_action = action_digest(data["plan"])
    owner_key = inv_owner["key"]

    pause_for_step(step_pause)
    (init_room, init_rev), init_dec, init_alloc, init_res = read_snapshot(db_path)
    require((init_room, init_rev) == ("OPEN", 1), "unexpected initial room state")
    require(not init_dec and not init_alloc and not init_res, "database not empty at start")
    initial = {"room": init_room, "revision": init_rev, "decisions": 0, "allocations": 0, "results": 0}
    if step_pause:
        print(f"OBSERVED step=0/{len(schedule)} state=INITIAL", file=sys.stderr, flush=True)

    observations = []
    expected_decisions = []
    committed_item = None
    final_result_digest = None
    seen_rooms = {1: "OPEN"}

    for idx, exp in enumerate(expected):
        pause_for_step(step_pause)
        (room, rev), decisions, allocated, result = read_snapshot(db_path)
        require((room, rev) == (exp["room"], exp["revision"]), f"unexpected room/revision at step {idx}")
        seen_rooms[rev] = room
        if exp["decision"] is not None:
            expected_decisions.append((expected_action, rev, exp["decision"]))
        require(decisions == expected_decisions, f"unexpected decisions at step {idx}")

        if exp["allocations"] == 0:
            require(allocated == [], f"unauthorized allocation at step {idx}")
            require(result == [], f"unexpected terminal result at step {idx}")
            step_res_digest = None
        else:
            require(
                allocated == [(expected_action, owner_key, exp["open_revision"])]
                and seen_rooms.get(exp["open_revision"]) == "OPEN",
                f"invalid allocation at step {idx}",
            )
            require(len(result) == 1 and result[0][0] == 1, f"missing terminal result at step {idx}")
            item_raw = result[0][1]
            if committed_item is None:
                parsed = json.loads(item_raw)
                require(
                    isinstance(parsed, dict)
                    and parsed.get("receipt", {}).get("disposition") == "EFFECT_FINAL"
                    and parsed.get("receipt", {}).get("action_intent_digest") == expected_action,
                    "invalid committed result row",
                )
                committed_item = item_raw
                final_result_digest = sha256(item_raw.encode("ascii")).hexdigest()
            else:
                require(item_raw == committed_item, f"committed result mutated at step {idx}")
            step_res_digest = final_result_digest

        observations.append({
            "step": idx,
            "room": room,
            "revision": rev,
            "decision": exp["decision"],
            "decisions": len(decisions),
            "allocations": len(allocated),
            "allocated_revisions": [r for _, _, r in allocated],
            "results": len(result),
            "result_digest": step_res_digest,
        })
        if step_pause:
            print(f"OBSERVED step={idx + 1}/{len(schedule)} state={room}", file=sys.stderr, flush=True)

    require(final_result_digest is not None, "no committed result observed")
    with TemporaryDirectory() as workspace:
        key_path = Path(workspace) / "observer.pem"
        obs_pub = node_keygen(key_path)
        obs_fp = fingerprint(obs_pub)
        attestation = {
            "schema": OBSERVER_DOMAIN,
            "challenge_digest": challenge_digest,
            "observer_fingerprint": obs_fp,
            "schedule": schedule,
            "initial": initial,
            "observations": observations,
            "observed_result_digest": final_result_digest,
            "programs": program_metadata(include_receiver=False),
            "scope": SCOPE,
        }
        sig = node_sign(key_path, OBSERVER_DOMAIN, attestation)
    write(output, dict(observer=obs_pub, attestation=attestation, attestation_signature=sig))
    print(obs_fp)


def issue(path, fixture):
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    with TemporaryDirectory() as workspace:
        rig = fixture.Rig(Path(workspace))
        rig.p = replace(rig.p, quote_digest=secrets.token_hex(32))
        pub = rig.keys["guest"].public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo)
        digest = write(path, dict(
            guest=pub.decode("ascii"),
            plan=asdict(rig.p),
            command=rig.start(),
            schedule=draw_schedule(),
        ))
    print(digest)


def verifier(name, pem):
    from cryptography.hazmat.primitives.serialization import load_pem_public_key
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from wwaa_core.canonical import unb64
    key = load_pem_public_key(pem.encode("ascii"))
    require(isinstance(key, Ed25519PublicKey), "wrong public key type")

    def verify_sig(issuer, message, signature):
        require(name == issuer, "issuer mismatch")
        key.verify(unb64(signature, 64), message)
        return True
    return verify_sig


def verify_signed_object(pem, domain, body, signature):
    from cryptography.hazmat.primitives.serialization import load_pem_public_key
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from wwaa_core.canonical import unb64
    key = load_pem_public_key(pem.encode("ascii"))
    require(isinstance(key, Ed25519PublicKey), "wrong public key type")
    require(type(signature) is str, "missing signature")
    key.verify(unb64(signature, 64), (domain + "\0" + wire(body)).encode("ascii"))


def verify_programs(actual, *, include_receiver):
    expected_keys = {"exchange.py", "node", "python"} | ({"receiver.mjs"} if include_receiver else set())
    require(isinstance(actual, dict) and set(actual) == expected_keys, "wrong program metadata fields")
    require(actual["exchange.py"] == normalized_sha256(HERE), "exchange.py checksum mismatch")
    if include_receiver:
        require(actual["receiver.mjs"] == normalized_sha256(NODE), "receiver.mjs checksum mismatch")
    require(type(actual["python"]) is str and bool(actual["python"].strip()), "missing python version")
    require(type(actual["node"]) is str and bool(actual["node"].strip()), "missing node version")


def verify(data, challenge_digest, response, pin, fixture, commerce, att_pkg=None, obs_pin=None):
    require(fingerprint(response["owner"]) == pin, "operator fingerprint mismatch")
    nonce = data["plan"]["quote_digest"]
    require(re.fullmatch("[0-9a-f]{64}", nonce), "wrong nonce format")
    first_open = check_schedule(data["schedule"])
    schedule = data["schedule"]
    expected = expected_steps(schedule)

    plan = replace(fixture.stay(), quote_digest=nonce)
    require(wire(asdict(plan)) == wire(data["plan"]), "outside fixture scope")
    guest = verifier(plan.principal, data["guest"])
    command = commerce.checked(data["command"], commerce.REQUEST, plan.principal, guest)
    require(wire(command) == wire(commerce.request(plan, "EXECUTE", plan.op)), "wrong command")

    owner = next(o for o in plan.owners if o.role == "INVENTORY")
    check = verifier(owner.issuer, response["owner"])
    receipts = response["receipts"]
    require(type(receipts) is list and len(receipts) == len(schedule), "unexpected receipt count")

    final_unsigned_digest = None
    for package, exp in zip(receipts, expected):
        body = commerce.validate(package, plan, owner, check)
        state = "EFFECT_FINAL" if exp["results"] else "PENDING"
        expected_stmt = commerce.statement(plan, owner, state, exp["results"], 5)
        canonical_item = dict(receipt=body, proof=package["proof"])
        require(wire(canonical_item) == wire(expected_stmt), "unexpected result")
        if exp["step"] == first_open:
            final_unsigned_digest = sha256(wire(canonical_item).encode("ascii")).hexdigest()
        elif exp["step"] > first_open:
            require(package == receipts[first_open], "replay changed")

    report = response["report"]
    require(isinstance(report, dict), "malformed report")
    verify_signed_object(response["owner"], REPORT_DOMAIN, report, response["report_signature"])
    require(set(report) == {
        "schema", "challenge_digest", "owner_fingerprint", "schedule", "observations", "programs", "scope"
    }, "wrong report fields")
    require(report["schema"] == REPORT_DOMAIN, "wrong report schema")
    require(report["challenge_digest"] == challenge_digest, "report challenge digest mismatch")
    require(report["owner_fingerprint"] == pin, "report owner fingerprint mismatch")
    require(report["schedule"] == schedule, "report schedule mismatch")
    require(report["scope"] == SCOPE, "unexpected report scope")
    verify_programs(report["programs"], include_receiver=True)

    expected_obs = [
        {
            "step": exp["step"],
            "room": exp["room"],
            "revision": exp["revision"],
            "decision": exp["decision"],
            "decisions": exp["decisions"],
            "allocations": exp["allocations"],
            "results": exp["results"],
            "receipt_digest": sha256(wire(pkg).encode("ascii")).hexdigest(),
        }
        for pkg, exp in zip(receipts, expected)
    ]
    require(wire(report["observations"]) == wire(expected_obs), "inconsistent operator observations")

    if att_pkg is None:
        print(
            "PASS (2-party only; NO independent observer): operator receipts and signed report match "
            "the challenge schedule. Does NOT prove receiver execution, DB writes, absence of bypass, "
            "or separate operators/hosts."
        )
        return

    require(obs_pin is not None, "missing observer fingerprint")
    require(obs_pin != pin, "operator and observer keys must differ")
    require(fingerprint(att_pkg["observer"]) == obs_pin, "observer fingerprint mismatch")
    att = att_pkg["attestation"]
    require(isinstance(att, dict), "malformed attestation")
    verify_signed_object(att_pkg["observer"], OBSERVER_DOMAIN, att, att_pkg["attestation_signature"])
    require(set(att) == {
        "schema", "challenge_digest", "observer_fingerprint", "schedule", "initial",
        "observations", "observed_result_digest", "programs", "scope",
    }, "wrong attestation fields")
    require(att["schema"] == OBSERVER_DOMAIN, "wrong attestation schema")
    require(att["challenge_digest"] == challenge_digest, "attestation challenge digest mismatch")
    require(att["observer_fingerprint"] == obs_pin, "attestation observer fingerprint mismatch")
    require(att["schedule"] == schedule, "attestation schedule mismatch")
    require(att["scope"] == SCOPE, "unexpected attestation scope")
    require(att["initial"] == {
        "room": "OPEN", "revision": 1, "decisions": 0, "allocations": 0, "results": 0
    }, "unexpected initial state")
    require(att["observed_result_digest"] == final_unsigned_digest, "observer DB result mismatches receipt")
    verify_programs(att["programs"], include_receiver=False)

    expected_att_obs = [
        {
            "step": exp["step"],
            "room": exp["room"],
            "revision": exp["revision"],
            "decision": exp["decision"],
            "decisions": exp["decisions"],
            "allocations": exp["allocations"],
            "allocated_revisions": [exp["open_revision"]] if exp["allocations"] else [],
            "results": exp["results"],
            "result_digest": final_unsigned_digest if exp["results"] else None,
        }
        for exp in expected
    ]
    require(wire(att["observations"]) == wire(expected_att_obs), "inconsistent observer observations")
    print(
        "PASS (with observer attestation): operator receipts, signed report, and observer DB "
        "attestation match the challenge schedule. Does NOT prove separate hosts, non-collusion, "
        "or production deployment."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="step", required=True)

    p_issue = commands.add_parser("issue")
    p_issue.add_argument("challenge", type=Path)
    p_issue.add_argument("--sdk", type=Path, required=True)

    p_operate = commands.add_parser("operate")
    p_operate.add_argument("challenge", type=Path)
    p_operate.add_argument("response", type=Path)
    p_operate.add_argument("--db", type=Path, default=None)
    p_operate.add_argument("--step-pause", action="store_true")

    p_observe = commands.add_parser("observe")
    p_observe.add_argument("challenge", type=Path)
    p_observe.add_argument("db", type=Path)
    p_observe.add_argument("attestation", type=Path)
    p_observe.add_argument("--step-pause", action="store_true")

    p_verify = commands.add_parser("verify")
    p_verify.add_argument("challenge", type=Path)
    p_verify.add_argument("response", type=Path)
    p_verify.add_argument("--sdk", type=Path, required=True)
    p_verify.add_argument("--fingerprint", required=True)
    p_verify.add_argument("--attestation", type=Path, default=None)
    p_verify.add_argument("--observer-fingerprint", default=None)

    args = parser.parse_args()
    if args.step != "issue":
        challenge, challenge_digest = read(args.challenge, ("command", "guest", "plan", "schedule"))
    if args.step == "operate":
        return operate(challenge, challenge_digest, args.response, args.db, args.step_pause)
    if args.step == "observe":
        return observe(challenge, challenge_digest, args.db, args.attestation, args.step_pause)

    sdk = args.sdk.resolve()
    sys.path[:0] = [str(sdk), str(sdk / "tests")]
    import test_commerce
    from wwaa_core import commerce
    require(Path(test_commerce.__file__).resolve() == sdk / "tests/test_commerce.py"
            and Path(commerce.__file__).resolve() == sdk / "wwaa_core/commerce.py", "wrong SDK")
    if args.step == "issue":
        return issue(args.challenge, test_commerce)

    require((args.attestation is None) == (args.observer_fingerprint is None),
            "pass both --attestation and --observer-fingerprint together")
    response, _ = read(args.response, ("owner", "receipts", "report", "report_signature"))
    att_pkg = None
    if args.attestation is not None:
        att_pkg, _ = read(args.attestation, ("observer", "attestation", "attestation_signature"))
    verify(
        challenge, challenge_digest, response, args.fingerprint,
        test_commerce, commerce, att_pkg, args.observer_fingerprint,
    )


if __name__ == "__main__":
    main()
