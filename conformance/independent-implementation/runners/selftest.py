#!/usr/bin/env python3
"""Self-test for conformance/independent-implementation/runners/run.py using tiny fake stub programs.

Starts a fixture-following stub and stubs with planted faults:
  1. accepts everything
  2. wrong status
  3. crash
  4. silence (timeout)
  5. swapped candidate (including directory handover)
  6. unsupported operation (must be counted as unsupported, never pass)
  7. divergent choice on open cases (must be reported, exit code stays 0)

Also checks the runner's JSON output against examination-result.schema.json.
"""

import hashlib
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RUNNER_DIR = Path(__file__).resolve().parent
SUITE_DIR = RUNNER_DIR.parent
FIXTURES_DIR = SUITE_DIR / "fixtures"
RUN_PY = RUNNER_DIR / "run.py"
CHECK_SCHEMAS_PY = RUNNER_DIR / "check_schemas.py"
RESULT_SCHEMA = SUITE_DIR / "examination-result.schema.json"

FIXTURE_FILES = [
    "canonical.json",
    "offer.json",
    "signature.json",
    "directory.json",
    "evidence.json",
    "cases.json",
]


def load_case_index():
    idx = {}
    for fname in FIXTURE_FILES:
        doc = json.loads((FIXTURES_DIR / fname).read_text(encoding="utf-8"))
        for c in doc["cases"]:
            idx[c["id"]] = c
    return idx


def fake_sign(raw_body, secret_key):
    """Deterministic fake 128-hex signature for self-testing the runner only."""
    try:
        obj = json.loads(raw_body)
    except Exception:
        return None
    if not isinstance(obj, dict):
        return None
    digest = hashlib.sha256((secret_key + "|" + raw_body).encode("utf-8")).hexdigest()
    obj["signature"] = digest + digest
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def expected_response(req_id, case, choose_alt=0):
    if "open" in case:
        alts = case["allow"]
        spec = alts[min(choose_alt, len(alts) - 1)]
    else:
        spec = case["expect"]
    st = spec["status"]
    resp = {"id": req_id, "status": st}
    if st == "ok":
        if case["op"] == "offer.sign":
            rec = fake_sign(case["input"]["raw"], case["input"]["secret_key"])
            resp["value"] = {"record": rec}
        elif case["op"] == "directory.export":
            resp["value"] = {"records": []}
        else:
            resp["value"] = spec.get("value", {})
    elif st in ("refused", "unresolved"):
        resp["class"] = spec["class"][0]
        resp["reason"] = "stub expected refusal"
    elif st == "unsupported":
        resp["reason"] = "stub expected unsupported"
    return resp


def run_stub(mode):
    """Tiny stdio fake program implementing INTERFACE.md for selftest only."""
    cases = load_case_index()
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        req = json.loads(line)
        rid = req["id"]
        op = req["op"]
        inp = req.get("input")

        if op == "capabilities":
            resp = {
                "id": rid,
                "status": "ok",
                "value": {
                    "schema": "WWAA-IMPL-CAPABILITIES/0.1",
                    "implementation": {
                        "name": f"stub-{mode}",
                        "version": "0.0.1-selftest",
                        "vendor": "selftest",
                        "language": "Python",
                        "runtime": "CPython",
                        "source_available": True,
                        "source_reference": "conformance/independent-implementation/runners/selftest.py",
                    },
                    "interface": "WWAA-IMPL-EXAM/0.1",
                    "profiles": ["WWAP-SERVICE/0.1"],
                    "auth_profiles": ["EXAM-ED25519/0.1"],
                    "operations": [
                        "capabilities", "canonical", "offer.check", "offer.signing_input",
                        "offer.sign", "offer.verify", "directory.run", "directory.export",
                        "evidence.assess", "case.evaluate",
                    ],
                    "limits": ["Self-test stub only; not a protocol implementation."],
                },
            }
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue

        # Handle runner's internal offer.sign calls (probe-sign or r-N for $sign).
        if op == "offer.sign" and not rid.startswith("SIG-"):
            rec = fake_sign(inp["raw"], inp["secret_key"])
            resp = {"id": rid, "status": "ok", "value": {"record": rec}}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue

        cid = rid.split(":", 1)[0]
        is_export = ":export:" in rid
        is_ho = ":ho:" in rid

        # Planted fault modes.
        if mode == "crash" and cid == "OFF-001":
            sys.exit(2)

        if mode == "silence" and cid == "OFF-001":
            time.sleep(5.0)
            continue

        if mode == "accept_all":
            if op == "directory.export":
                recs = [s["ingest"] for s in inp["steps"] if "ingest" in s]
                resp = {"id": rid, "status": "ok", "value": {"records": recs}}
            else:
                resp = {"id": rid, "status": "ok", "value": {"kind": "offer", "body": {}}}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue

        if mode == "wrong_status" and cid == "OFF-001":
            resp = {"id": rid, "status": "refused", "class": "MALFORMED", "reason": "planted wrong status"}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue

        if mode == "unsupported_evd" and op == "evidence.assess":
            resp = {"id": rid, "status": "unsupported", "reason": "planted unsupported op"}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue

        if is_export:
            recs = [s["ingest"] for s in inp["steps"] if "ingest" in s]
            resp = {"id": rid, "status": "ok", "value": {"records": recs}}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue

        case = cases[cid]
        alt_idx = 1 if mode == "good_alt_open" else 0
        resp = expected_response(rid, case, choose_alt=alt_idx)

        if mode == "swapped_candidate" and op == "directory.run" and cid == "DIR-001":
            val = json.loads(json.dumps(resp["value"]))
            if val.get("candidates"):
                val["candidates"][0]["issuer"] = "demo:swapped"
            resp["value"] = val
        elif is_ho and mode == "swapped_candidate" and cid == "DIR-001":
            val = json.loads(json.dumps(resp["value"]))
            if val.get("candidates"):
                val["candidates"][0]["issuer"] = "demo:swapped"
            resp["value"] = val

        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()


def invoke_runner(impl_a, impl_b, extra_args=None, out_path=None):
    cmd = [
        sys.executable, str(RUN_PY),
        "--impl", f"{impl_a[0]}={sys.executable} {__file__} --stub {impl_a[1]}",
        "--impl", f"{impl_b[0]}={sys.executable} {__file__} --stub {impl_b[1]}",
        "--timeout", "0.4",
    ]
    if extra_args:
        cmd.extend(extra_args)
    if out_path:
        cmd.extend(["--out", str(out_path)])
    proc = subprocess.run(cmd, capture_output=True, text=True)
    data = json.loads(Path(out_path).read_text(encoding="utf-8")) if out_path and Path(out_path).exists() else None
    return proc.returncode, proc.stdout, proc.stderr, data


def run_selftest():
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)

        # 1. Two good stubs across the full suite with --signer all (all 4 directions + handovers).
        out_good = tmp_dir / "good.json"
        rc, stdout, stderr, data = invoke_runner(
            ("good_a", "good"), ("good_b", "good"),
            extra_args=["--signer", "all"], out_path=out_good,
        )
        assert rc == 0, f"Expected rc=0 for good_a vs good_b, got {rc}\n{stdout}\n{stderr}"
        s = data["summary"]
        assert s["fail"] == 0 and s["handover_fail"] == 0 and s["disagreements"] == 0, f"Unexpected failures: {s}"
        assert s["handover_pass"] > 0, "Expected directory handovers to run and pass"
        # Validate runner output against examination-result.schema.json.
        chk = subprocess.run([sys.executable, str(CHECK_SCHEMAS_PY), str(RESULT_SCHEMA), str(out_good)],
                             capture_output=True, text=True)
        assert chk.returncode == 0, f"Result failed schema check:\n{chk.stdout}\n{chk.stderr}"
        print(f"PASS 1/7 good_a vs good_b (--signer all): cases={s['total_cases']} pass={s['pass']} open={s['open']} handover_pass={s['handover_pass']} schema=OK")

        # 2. Fault: accepts everything.
        out_acc = tmp_dir / "accept_all.json"
        rc, _, _, data = invoke_runner(("good_a", "good"), ("bad", "accept_all"),
                                       extra_args=["--only", "OFF-0"], out_path=out_acc)
        assert rc != 0 and data["summary"]["fail"] > 0 and data["summary"]["disagreements"] > 0
        print(f"PASS 2/7 fault accept_all caught: fail={data['summary']['fail']} disagreements={data['summary']['disagreements']}")

        # 3. Fault: wrong status.
        out_ws = tmp_dir / "wrong_status.json"
        rc, _, _, data = invoke_runner(("good_a", "good"), ("bad", "wrong_status"),
                                       extra_args=["--only", "OFF-001"], out_path=out_ws)
        assert rc != 0 and data["summary"]["fail"] == 1 and data["summary"]["disagreements"] == 1
        assert any(d["kind"] == "status" for d in data["disagreements"])
        print("PASS 3/7 fault wrong_status caught: status fail and status disagreement recorded")

        # 4. Fault: crash.
        out_cr = tmp_dir / "crash.json"
        rc, _, _, data = invoke_runner(("good_a", "good"), ("bad", "crash"),
                                       extra_args=["--only", "OFF-00"], out_path=out_cr)
        assert rc != 0 and data["summary"]["fail"] == 1
        crash_res = [r for r in data["results"] if r["impl"] == "bad" and r["case_id"] == "OFF-001"][0]
        assert "exited unexpectedly" in crash_res["detail"]
        later_ok = [r for r in data["results"] if r["impl"] == "bad" and r["case_id"] == "OFF-002"][0]
        assert later_ok["outcome"] == "pass", "Runner did not recover after crash"
        print("PASS 4/7 fault crash caught and runner survived to run subsequent cases")

        # 5. Fault: silence (timeout).
        out_sil = tmp_dir / "silence.json"
        rc, _, _, data = invoke_runner(("good_a", "good"), ("bad", "silence"),
                                       extra_args=["--only", "OFF-00"], out_path=out_sil)
        assert rc != 0 and data["summary"]["fail"] == 1
        sil_res = [r for r in data["results"] if r["impl"] == "bad" and r["case_id"] == "OFF-001"][0]
        assert "timeout" in sil_res["detail"]
        later_ok = [r for r in data["results"] if r["impl"] == "bad" and r["case_id"] == "OFF-002"][0]
        assert later_ok["outcome"] == "pass", "Runner did not recover after timeout"
        print("PASS 5/7 fault silence caught with timeout and runner recovered for subsequent cases")

        # 6. Fault: swapped candidate in directory.run and handover.
        out_sw = tmp_dir / "swapped.json"
        rc, _, _, data = invoke_runner(("good_a", "good"), ("bad", "swapped_candidate"),
                                       extra_args=["--only", "DIR-001"], out_path=out_sw)
        assert rc != 0 and data["summary"]["fail"] >= 1 and data["summary"]["handover_fail"] >= 1
        assert any(d["kind"] == "value" for d in data["disagreements"])
        assert any(d["kind"] == "handover" for d in data["disagreements"])
        print(f"PASS 6/7 fault swapped_candidate caught: fail={data['summary']['fail']} handover_fail={data['summary']['handover_fail']} disagreements={data['summary']['disagreements']}")

        # 7. Unsupported op (counted as unsupported, never pass) + divergent choice on open cases (exit 0).
        out_un = tmp_dir / "unsup.json"
        rc, _, _, data = invoke_runner(("good_a", "good"), ("partial", "unsupported_evd"),
                                       extra_args=["--only", "EVD-001"], out_path=out_un)
        assert rc == 0 and data["summary"]["unsupported"] == 1 and data["summary"]["pass"] == 1
        out_op = tmp_dir / "open_diff.json"
        rc, _, _, data = invoke_runner(("good_a", "good"), ("good_alt", "good_alt_open"),
                                       extra_args=["--only", "CAN-009"], out_path=out_op)
        assert rc == 0 and data["summary"]["open"] == 2 and data["summary"]["disagreements_open"] == 1 and data["summary"]["disagreements"] == 0
        print("PASS 7/7 unsupported op counted (never pass) and open-case divergence kept exit=0")

    print("\nAll 7 self-test checks passed.")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--stub":
        run_stub(sys.argv[2])
    else:
        run_selftest()
