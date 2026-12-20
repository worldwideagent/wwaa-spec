"""Reproduce the WWAA broker decision matrix against reviewed local source files.

Usage: python check_broker.py /path/to/wwaa
Requires rfc8785 and cryptography. No network services, real accounts or real funds.
"""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

COMMIT = "6b04d58e90952506ad4ea8fb17ae5ea7e23a5b5d"
SOURCE_SHA256 = {
    "__init__.py": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "broker.py": "17da1d2854cc62a4e9c3a35f220cb7696de4f1625bdc97f7c582284ca34d0fca",
    "mandate.py": "f9a895f5e40a91c4c9ffe136b8df58fb0ec82033007de811e2cd5ca6199998e2",
    "canonical.py": "dc26acfe0c6e15f327a0136d7e49440eba335a075166fd3fce32b126f016f621",
}


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    source = parser.parse_args().checkout.resolve()
    for filename, expected in SOURCE_SHA256.items():
        data = (source / "wwaa_core" / filename).read_bytes()
        check(hashlib.sha256(data).hexdigest() == expected, "Source mismatch in " + filename)
    sys.path.insert(0, str(source))
    from wwaa_core.broker import Broker, Intent
    from wwaa_core.canonical import canonical_bytes
    from wwaa_core.mandate import Mandate

    def trial(outcome, signed, expected, mismatch=None):
        # One operation and a fresh provider fixture per independent trial.
        root = Mandate("guest", "booking-agent", {"BOOK"}, {"host-a"}, set(), 10, 200)
        intent = Intent("op-1", "BOOK", "host-a", 8, "terms-1", "stay-1")
        broker = Broker(root)
        check(broker.reserve(intent, root, 80) == "ALLOW", "Initial authorization")
        check(broker.dropped_ack("op-1") == "unknown", "Lost acknowledgement")
        check(broker.reserve(intent, root, 81) == "unknown", "Same operation retry")
        check(broker.remaining == 2, "Outstanding reservation")
        evidence = {
            "operation_id": "op-1",
            "intent_cid": broker.snapshot()["op-1"]["intent_cid"],
            "provider": "host-a",
            "outcome": outcome,
        }
        if mismatch:
            evidence[mismatch] = "other"
        key = Ed25519PrivateKey.generate()
        public = key.public_key()
        message = canonical_bytes(evidence)
        signature = key.sign(message) if signed else b""
        if signed:
            public.verify(signature, message)  # Check even where the broker skips the hook.
        calls = []

        def verify_provider(provider, encoded, sig):
            calls.append(provider)
            check(provider == "host-a", "Unexpected verifier identity")
            public.verify(sig, encoded)
            return True

        status = broker.reconcile("op-1", evidence, signature, verify_provider)
        actual = (status, broker.remaining, len(calls))
        check(actual == expected, repr((outcome, signed, mismatch, expected, actual)))
        return {
            "outcome": outcome,
            "fixture_signed": signed,
            "mismatched_field": mismatch,
            "broker_verifier_calls": len(calls),
            "local_status": status,
            "budget_remaining": broker.remaining,
        }

    unchanged = ("unknown", 2, 0)
    rows = [
        trial("not_found", False, unchanged),
        trial("not_found", True, unchanged),
        trial("expired", True, unchanged),
        trial("cancelled", True, unchanged),
        trial("rejected", False, unchanged),
        trial("rejected", True, ("released", 10, 1)),
        trial("confirmed", True, ("captured", 2, 1)),
    ]
    controls = [trial("rejected", True, unchanged, field)
                for field in ("operation_id", "intent_cid", "provider")]
    print(json.dumps({
        "source": "https://github.com/worldwideagent/wwaa/tree/" + COMMIT,
        "wwaa_core_sha256": SOURCE_SHA256,
        "python": platform.python_version(),
        "dependencies": {p: importlib.metadata.version(p) for p in ("rfc8785", "cryptography")},
        "method": "Fresh in-memory broker, original reserve repeated after dropped acknowledgement. Disposable Ed25519 fixture only.",
        "scope": "Local budget decisions only. No native WWAA signer, merchant, inventory or payment rail.",
        "budget": 10, "reservation": 8, "before_reconciliation": 2,
        "matrix": rows,
        "binding_controls": controls,
        "checks": "passed",
    }, indent=2))


if __name__ == "__main__":
    main()
