"""Disposable two-operator CORE-102 check. See EXCHANGE.md for trust limits."""
import argparse
from contextlib import closing
from dataclasses import asdict, replace
from hashlib import sha256
from http.client import HTTPConnection
import json
from pathlib import Path
import re
import secrets
import sqlite3
from subprocess import PIPE, Popen
import sys
from tempfile import TemporaryDirectory

NODE = Path(__file__).resolve().with_name("receiver.mjs")
# Room, revision, new decision, cumulative decisions, allocations, terminal results.
EXPECTED = [
    ["CLOSED", 2, "DEFEATED", 1, 0, 0],
    ["GAP", 3, "UNRESOLVED", 2, 0, 0],
    ["OPEN", 4, "PRESERVED", 3, 1, 1],
    ["CLOSED", 5, None, 3, 1, 1],
]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def wire(value):
    # Exact compact fixture encoding. All identifiers and keys here are ASCII.
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def read(path, fields):
    with path.open("rb") as f:
        raw = f.read(65537)
    require(len(raw) <= 65536, "oversize input")
    obj = json.loads(raw)
    require(isinstance(obj, dict) and set(obj) == set(fields), "wrong fields")
    require(raw == wire(obj).encode("ascii"), "expected original compact JSON")
    return obj


def write(path, value):
    with path.open("xb") as f:
        f.write(wire(value).encode("ascii"))


def fingerprint(pub):
    return sha256(pub.encode("ascii")).hexdigest()


def operate(data, output):
    require(data["guest"].startswith("-----BEGIN PUBLIC KEY-----"), "expected public key")
    require(data["plan"]["asset"] == "TEST" and data["command"]["kind"] == "EXECUTE",
            "expected synthetic execution")
    access = secrets.token_hex(32)
    packages, observations = [], []
    with TemporaryDirectory() as workspace:
        root = Path(workspace)
        write(root / "enrollment.json", dict(guest=data["guest"], plan=data["plan"], access=access))
        with Popen(["node", str(NODE)], cwd=root, stdin=PIPE, stdout=PIPE, text=True) as child:
            hello = json.loads(child.stdout.readline())
            url = (root / "inventory.db").as_uri() + "?mode=ro"
            with closing(sqlite3.connect(url, uri=True)) as reader:
                for state in ("CLOSED", "GAP", "OPEN", "CLOSED"):
                    print(state, file=child.stdin, flush=True)
                    require(json.loads(child.stdout.readline())["state"] == state, "room change")
                    with closing(HTTPConnection("127.0.0.1", hello["port"], timeout=5)) as client:
                        client.request("POST", "/command", wire(data["command"]),
                                       headers={"Authorization": "Bearer " + access})
                        reply = client.getresponse()
                        require(reply.status == 200, "receiver rejected command")
                        packages.append(json.loads(reply.read()))
                    room, rev = reader.execute("SELECT state, revision FROM room").fetchone()
                    decision = reader.execute("SELECT outcome FROM decisions WHERE revision=?", (rev,)).fetchone()
                    counts = [reader.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
                              for table in ("decisions", "allocated", "result")]
                    observations.append([room, rev, decision[0] if decision else None, *counts])
            child.stdin.close()
            require(child.wait(timeout=10) == 0, "receiver failed")
    require(observations == EXPECTED, "unexpected local history")
    write(output, dict(owner=hello["pub"], receipts=packages, unsigned=observations))
    print(fingerprint(hello["pub"]))


def issue(path, fixture):
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    with TemporaryDirectory() as workspace:
        rig = fixture.Rig(Path(workspace))
        rig.p = replace(rig.p, quote_digest=secrets.token_hex(32))
        pub = rig.keys["guest"].public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo)
        write(path, dict(guest=pub.decode("ascii"), plan=asdict(rig.p), command=rig.start()))


def verifier(name, pem):
    from cryptography.hazmat.primitives.serialization import load_pem_public_key
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from wwaa_core.canonical import unb64
    key = load_pem_public_key(pem.encode("ascii"))
    require(isinstance(key, Ed25519PublicKey), "wrong public key type")

    def verify(issuer, message, signature):
        require(name == issuer, "issuer mismatch")
        key.verify(unb64(signature, 64), message)
        return True
    return verify


def verify(data, response, pin, fixture, commerce):
    require(fingerprint(response["owner"]) == pin, "operator fingerprint mismatch")
    nonce = data["plan"]["quote_digest"]
    require(re.fullmatch("[0-9a-f]{64}", nonce), "wrong nonce format")
    plan = replace(fixture.stay(), quote_digest=nonce)
    require(wire(asdict(plan)) == wire(data["plan"]), "outside fixture scope")
    guest = verifier(plan.principal, data["guest"])
    command = commerce.checked(data["command"], commerce.REQUEST, plan.principal, guest)
    require(wire(command) == wire(commerce.request(plan, "EXECUTE", plan.op)), "wrong command")
    owner = next(o for o in plan.owners if o.role == "INVENTORY")
    check = verifier(owner.issuer, response["owner"])
    receipts = response["receipts"]
    require(type(receipts) is list and len(receipts) == 4, "expected four results")
    for package, row in zip(receipts, EXPECTED):
        body = commerce.validate(package, plan, owner, check)
        state = "EFFECT_FINAL" if row[-1] else "PENDING"
        expected = commerce.statement(plan, owner, state, row[-1], 5)
        require(wire(dict(receipt=body, proof=package["proof"])) == wire(expected), "unexpected result")
    require(receipts[2] == receipts[3], "replay changed")
    require(wire(response["unsigned"]) == wire(EXPECTED), "inconsistent observations")
    print("Signed inventory results match. Counts, decisions and their order are unsigned operator claims.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="step", required=True)
    for step in ("issue", "operate", "verify"):
        cmd = commands.add_parser(step)
        cmd.add_argument("challenge", type=Path)
        if step != "issue":
            cmd.add_argument("response", type=Path)
        if step != "operate":
            cmd.add_argument("--sdk", type=Path, required=True)
        if step == "verify":
            cmd.add_argument("--fingerprint", required=True)
    args = parser.parse_args()
    if args.step != "issue":
        challenge = read(args.challenge, ("guest", "plan", "command"))
    if args.step == "operate":
        return operate(challenge, args.response)
    sdk = args.sdk.resolve()
    sys.path[:0] = [str(sdk), str(sdk / "tests")]
    import test_commerce
    from wwaa_core import commerce
    require(Path(test_commerce.__file__).resolve() == sdk / "tests/test_commerce.py"
            and Path(commerce.__file__).resolve() == sdk / "wwaa_core/commerce.py", "wrong SDK")
    if args.step == "issue":
        return issue(args.challenge, test_commerce)
    response = read(args.response, ("owner", "receipts", "unsigned"))
    verify(challenge, response, args.fingerprint, test_commerce, commerce)


if __name__ == "__main__":
    main()
