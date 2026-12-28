"""Read the Core signature inputs. Use an installed OpenSSL with these suites."""

import base64
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

# Last arc of the NIST signature algorithm OID 2.16.840.1.101.3.4.3.n.
ALGORITHMS = {"ml-dsa-65": 18, "slh-dsa-shake-128s": 26, "slh-dsa-shake-128f": 27,
              "slh-dsa-shake-256s": 30, "slh-dsa-shake-256f": 31}


def decode(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def der(tag, data):
    size = len(data)
    length = size.to_bytes(max(1, (size.bit_length() + 7) // 8), "big")
    if size >= 128:
        length = bytes([0x80 | len(length)]) + length
    return bytes([tag]) + length + data


def public_key(suite, raw):
    """Wrap the raw WWAP public key in SubjectPublicKeyInfo for the command line."""
    oid = bytes.fromhex("6086480165030403") + bytes([ALGORITHMS[suite]])
    return der(0x30, der(0x30, der(0x06, oid)) + der(0x03, b"\0" + raw))


def verify(case):
    with TemporaryDirectory() as folder:
        here = Path(folder)
        (here / "key").write_bytes(public_key(case["suite"], decode(case["public_key"])))
        (here / "message").write_bytes(bytes.fromhex(case["message"]))
        (here / "signature").write_bytes(decode(case["signature"]))
        result = subprocess.run(["openssl", "pkeyutl", "-verify", "-rawin", "-pubin", "-keyform", "DER",
                                 "-inkey", "key", "-in", "message", "-sigfile", "signature"],
                                cwd=folder, capture_output=True)
    if result.returncode == 0:
        return {"valid": True}
    if result.returncode == 1 and b"Signature Verification Failure" in result.stdout:
        return {"valid": False}
    # A missing algorithm or a command error is not an answer about a signature.
    raise RuntimeError(f"{case['id']}: {result.stderr.decode()}")


if __name__ == "__main__":
    group = "core/signatures"
    cases = json.load(sys.stdin)[group]["cases"]
    print(json.dumps({group: {case["id"]: verify(case) for case in cases}}))
