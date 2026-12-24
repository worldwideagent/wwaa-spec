#!/usr/bin/env python3
"""Language-neutral examination runner for WWAP-SERVICE/0.1 (Python 3.9+ stdlib only)."""

import argparse
import copy
import datetime
import hashlib
import json
import platform
import queue
import shlex
import subprocess
import sys
import threading
from pathlib import Path

RUNNER_DIR = Path(__file__).resolve().parent
SUITE_DIR = RUNNER_DIR.parent
DEFAULT_FIXTURES_DIR = SUITE_DIR / "fixtures"
CAPABILITIES_SCHEMA_PATH = SUITE_DIR / "implementation-capabilities.schema.json"
FIXTURE_FILES = [
    "canonical.json",
    "offer.json",
    "signature.json",
    "directory.json",
    "evidence.json",
    "cases.json",
]
ALL_OPERATIONS = [
    "capabilities",
    "canonical",
    "offer.check",
    "offer.signing_input",
    "offer.sign",
    "offer.verify",
    "directory.run",
    "directory.export",
    "evidence.assess",
    "case.evaluate",
]
ALL_QUERY_OPTIONS = [
    "role",
    "capability",
    "audience",
    "effect",
    "terms",
    "proof",
    "release",
    "asset_id",
    "rail_id",
    "exponent",
    "proof_policy",
    "finality",
    "operations",
    "issuers",
    "settlers",
    "include_sponsored",
    "paid",
]
TOOL_VERSION = "0.4"
LONG_TEXT_LIMIT = 4096
REPO_ROOT = SUITE_DIR.parents[1]
SPEC_FILES = (
    "conformance/independent-implementation/INTERFACE.md",
    "docs/proposals/independent-implementation/README.md",
    "docs/proposals/service-discovery/CONFORMANCE.md",
    "docs/proposals/service-discovery/PROFILE.md",
    "docs/proposals/service-discovery/README.md",
    "docs/proposals/service-discovery/vectors.json",
)

if str(RUNNER_DIR) not in sys.path:
    sys.path.insert(0, str(RUNNER_DIR))
from check_schemas import validate as schema_validate


def sha256_file(path):
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def _digest_files(paths, root):
    lines = "".join(f"{sha256_file(p)}  {p.relative_to(root).as_posix()}\n" for p in paths)
    return "sha256:" + hashlib.sha256(lines.encode("ascii")).hexdigest()


def specification_digest():
    """One digest over every text that sets a rule, or None outside the repository."""
    texts = [REPO_ROOT / rel for rel in sorted(SPEC_FILES)]
    if not all(p.is_file() for p in texts):
        return None
    return _digest_files(texts, REPO_ROOT)


def runner_digest():
    """One digest over the programs of the examination itself (runners/*.py)."""
    programs = sorted(RUNNER_DIR.glob("*.py"))
    if not programs:
        return None
    return _digest_files(programs, REPO_ROOT)


class ImplProcess:
    """Manages one stdio JSON-lines examination process with timeout and crash recovery."""

    def __init__(self, name, command, timeout=5.0):
        self.name = name
        self.command = command
        self.timeout = timeout
        self.proc = None
        self.out_q = None
        self.reader_thread = None
        self.req_counter = 0
        self.capabilities = None
        self.start()

    def start(self):
        self.close()
        args = shlex.split(self.command)
        self.proc = subprocess.Popen(
            args,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=None,
        )
        self.out_q = queue.Queue()
        self.reader_thread = threading.Thread(
            target=self._read_loop, args=(self.proc.stdout, self.out_q), daemon=True
        )
        self.reader_thread.start()

    @staticmethod
    def _read_loop(stream, out_q):
        try:
            while True:
                line = stream.readline()
                if not line:
                    out_q.put(None)
                    return
                out_q.put(line)
        except Exception as exc:
            out_q.put(exc)

    def close(self):
        if self.proc is not None:
            try:
                if self.proc.stdin:
                    self.proc.stdin.close()
            except Exception:
                pass
            try:
                self.proc.terminate()
                self.proc.wait(timeout=1.0)
            except Exception:
                try:
                    self.proc.kill()
                    self.proc.wait(timeout=1.0)
                except Exception:
                    pass
            self.proc = None

    def call(self, op, inp=None):
        """Send one request and return (ok_transport, response_or_error_str)."""
        if self.proc is None or self.proc.poll() is not None:
            self.start()
        self.req_counter += 1
        rid = f"r-{self.req_counter}"
        payload = {"id": rid, "op": op}
        if inp is not None:
            payload["input"] = inp
        raw_line = (json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
        try:
            self.proc.stdin.write(raw_line)
            self.proc.stdin.flush()
        except Exception as exc:
            self.start()
            return False, f"write error (process crashed): {exc}"

        try:
            item = self.out_q.get(timeout=self.timeout)
        except queue.Empty:
            self.start()
            return False, f"timeout after {self.timeout}s"

        if item is None:
            rc = self.proc.poll()
            self.start()
            return False, f"process exited unexpectedly (rc={rc})"
        if isinstance(item, Exception):
            self.start()
            return False, f"read error: {item}"

        try:
            text = item.decode("utf-8").strip()
            resp = json.loads(text)
        except Exception as exc:
            self.start()
            return False, f"invalid JSON output: {exc} (raw={item[:120]!r})"

        if not isinstance(resp, dict):
            return False, f"response is not a JSON object: {type(resp).__name__}"
        if resp.get("id") != rid:
            return False, f"response id mismatch: expected {rid!r}, got {resp.get('id')!r}"
        if resp.get("status") not in ("ok", "refused", "unresolved", "unsupported"):
            return False, f"invalid status: {resp.get('status')!r}"
        return True, resp


# ---------------------------------------------------------------------------
# Strict value comparison helpers (bool != int, unordered lists for dir/evd)
# ---------------------------------------------------------------------------
def strict_eq(a, b):
    if isinstance(a, bool) != isinstance(b, bool):
        return False
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        if set(a.keys()) != set(b.keys()):
            return False
        return all(strict_eq(a[k], b[k]) for k in a)
    if isinstance(a, list):
        if len(a) != len(b):
            return False
        return all(strict_eq(x, y) for x, y in zip(a, b))
    return a == b


def subset_match(expected, actual, unordered_lists=False):
    if isinstance(expected, dict) and "$type" in expected and set(expected.keys()) <= {"$type", "min_items"}:
        kind = expected["$type"]
        if kind == "nonempty_str":
            return isinstance(actual, str) and len(actual) > 0
        if kind == "list_of_nonempty_str":
            min_items = expected.get("min_items", 0)
            return (
                isinstance(actual, list)
                and len(actual) >= min_items
                and all(isinstance(x, str) and len(x) > 0 for x in actual)
            )
        raise ValueError(f"Unknown $type matcher: {kind!r}")
    if isinstance(expected, bool) != isinstance(actual, bool):
        return False
    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            return False
        for k, v in expected.items():
            if k not in actual:
                return False
            child_unordered = unordered_lists or (k == "candidates")
            if not subset_match(v, actual[k], unordered_lists=child_unordered):
                return False
        return True
    if isinstance(expected, list):
        if not isinstance(actual, list) or len(expected) != len(actual):
            return False
        if not unordered_lists:
            return all(subset_match(e, a, unordered_lists=False) for e, a in zip(expected, actual))
        return _bipartite_match(expected, actual)
    if type(expected) is not type(actual):
        return False
    return expected == actual


def _bipartite_match(expected_list, actual_list):
    """Exact 1-to-1 matching for small unordered lists (candidates, evidence subjects)."""
    n = len(expected_list)
    used = [False] * n

    def dfs(idx):
        if idx == n:
            return True
        exp = expected_list[idx]
        for j in range(n):
            if not used[j] and subset_match(exp, actual_list[j], unordered_lists=False):
                used[j] = True
                if dfs(idx + 1):
                    return True
                used[j] = False
        return False

    return dfs(0)


def unordered_exact_eq(list_a, list_b):
    if not isinstance(list_a, list) or not isinstance(list_b, list):
        return False
    if len(list_a) != len(list_b):
        return False
    used = [False] * len(list_b)

    def dfs(idx):
        if idx == len(list_a):
            return True
        for j in range(len(list_b)):
            if not used[j] and strict_eq(list_a[idx], list_b[j]):
                used[j] = True
                if dfs(idx + 1):
                    return True
                used[j] = False
        return False

    return dfs(0)


def match_outcome(resp, spec, op):
    """Return (matched_bool, reason_str) for one expected/allowed outcome spec."""
    status = resp.get("status")
    exp_status = spec.get("status")
    if status != exp_status:
        return False, f"expected status {exp_status!r}, got {status!r}"
    if exp_status in ("refused", "unresolved"):
        allowed_classes = spec.get("class")
        if allowed_classes is not None:
            got_cls = resp.get("class")
            if got_cls not in allowed_classes:
                return False, f"expected class in {allowed_classes!r}, got {got_cls!r}"
        return True, ""
    if exp_status == "unsupported":
        return True, ""
    if op == "directory.export":
        state_error = validate_handover_state(resp.get("value"))
        if state_error:
            return False, f"invalid successor state: {state_error}"
    if "value" in spec:
        if "value" not in resp:
            return False, "missing 'value' in ok response"
        unordered = op == "evidence.assess"
        if not subset_match(spec["value"], resp["value"], unordered_lists=unordered):
            return False, f"value mismatch: expected subset {spec['value']!r}, got {resp['value']!r}"
    return True, ""


# ---------------------------------------------------------------------------
# $sign resolution and patching
# ---------------------------------------------------------------------------
def contains_sign(obj):
    if isinstance(obj, dict):
        if "$sign" in obj:
            return True
        return any(contains_sign(v) for v in obj.values())
    if isinstance(obj, list):
        return any(contains_sign(v) for v in obj)
    return False


def pad_after_brace(text, target_bytes):
    idx = text.find("{")
    if idx < 0:
        raise ValueError("Cannot pad text without '{'")
    cur = len(text.encode("utf-8"))
    if cur > target_bytes:
        raise ValueError(f"Text already {cur} bytes, exceeds target {target_bytes}")
    return text[: idx + 1] + (" " * (target_bytes - cur)) + text[idx + 1 :]


def trim_long(obj, limit=LONG_TEXT_LIMIT):
    if isinstance(obj, str):
        raw_len = len(obj.encode("utf-8"))
        if raw_len > limit:
            return f"{obj[:256]}... [truncated, {raw_len} bytes]"
        return obj
    if isinstance(obj, list):
        return [trim_long(x, limit) for x in obj]
    if isinstance(obj, dict):
        return {k: trim_long(v, limit) for k, v in obj.items()}
    return obj


def resolve_pads(obj):
    if isinstance(obj, dict):
        if "$pad" in obj:
            spec = obj["$pad"]
            return pad_after_brace(spec["text"], spec["bytes"])
        return {k: resolve_pads(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [resolve_pads(item) for item in obj]
    return obj


def apply_patches(record_text, patches):
    for p in patches:
        op = p["op"]
        if op == "replace_raw":
            record_text = record_text.replace(p["old"], p["new"], 1)
            continue
        if op == "append_raw":
            record_text = record_text + p["suffix"]
            continue
        if op == "pad_bytes":
            record_text = pad_after_brace(record_text, p["bytes"])
            continue
        obj = json.loads(record_text)
        if op == "set":
            cur = obj
            for part in p["path"][:-1]:
                cur = cur[part]
            cur[p["path"][-1]] = p["value"]
            record_text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        elif op == "delete":
            cur = obj
            for part in p["path"][:-1]:
                cur = cur[part]
            del cur[p["path"][-1]]
            record_text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        elif op == "flip_sig":
            sig = obj["signature"]
            first = "1" if sig[0] == "0" else "0"
            obj["signature"] = first + sig[1:]
            record_text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        elif op == "upper_sig":
            obj["signature"] = obj["signature"].upper()
            record_text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        elif op == "truncate_sig":
            obj["signature"] = obj["signature"][: p["len"]]
            record_text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        elif op == "reformat":
            rev = {k: obj[k] for k in reversed(list(obj.keys()))}
            record_text = json.dumps(rev, ensure_ascii=False, indent=2)
        else:
            raise ValueError(f"Unknown patch op: {op}")
    return record_text


def resolve_signs(obj, signer_proc, keys, cache):
    """Recursively replace {'$sign': ...} and {'$pad': ...} with JSON strings.

    Returns (ok, resolved_obj_or_error_reason, is_signer_refusal).
    """
    if isinstance(obj, dict):
        if "$pad" in obj:
            spec = obj["$pad"]
            return True, pad_after_brace(spec["text"], spec["bytes"]), False
        if "$sign" in obj:
            spec = obj["$sign"]
            body = spec["body"]
            key_name = spec["key"]
            seed = keys[key_name]["seed"]
            ckey = (signer_proc.name, body, key_name)
            if ckey in cache:
                cached_ok, cached_val, cached_ref = cache[ckey]
                if not cached_ok:
                    return False, cached_val, cached_ref
                signed_text = cached_val
            else:
                tok, resp = signer_proc.call("offer.sign", {"raw": body, "secret_key": seed})
                if not tok:
                    cache[ckey] = (False, f"signer {signer_proc.name} failed: {resp}", False)
                    return False, cache[ckey][1], False
                if resp.get("status") != "ok" or not isinstance(resp.get("value"), dict) or not isinstance(resp["value"].get("record"), str):
                    reason = f"signer {signer_proc.name} returned {resp.get('status')} ({resp.get('class') or resp.get('reason', '')})"
                    cache[ckey] = (False, reason, True)
                    return False, reason, True
                signed_text = resp["value"]["record"]
                cache[ckey] = (True, signed_text, False)
            patches = spec.get("patch")
            if patches:
                signed_text = apply_patches(signed_text, patches)
            return True, signed_text, False

        out = {}
        for k, v in obj.items():
            ok, rv, is_ref = resolve_signs(v, signer_proc, keys, cache)
            if not ok:
                return False, rv, is_ref
            out[k] = rv
        return True, out, False

    if isinstance(obj, list):
        out = []
        for item in obj:
            ok, rv, is_ref = resolve_signs(item, signer_proc, keys, cache)
            if not ok:
                return False, rv, is_ref
            out.append(rv)
        return True, out, False

    return True, obj, False


# ---------------------------------------------------------------------------
# Cross-implementation comparison
# ---------------------------------------------------------------------------
def extract_signature(resp):
    try:
        rec = json.loads(resp["value"]["record"])
        return rec.get("signature")
    except Exception:
        return None


def compare_two_responses(op, resp_a, resp_b):
    """Return (agree_bool, kind_str, detail_str)."""
    sa, sb = resp_a.get("status"), resp_b.get("status")
    if sa != sb:
        return False, "status", f"status {sa!r} vs {sb!r}"
    if sa != "ok":
        if sa in ("refused", "unresolved") and resp_a.get("class") != resp_b.get("class"):
            return False, "class", f"class {resp_a.get('class')!r} vs {resp_b.get('class')!r}"
        return True, "", ""

    va, vb = resp_a.get("value"), resp_b.get("value")
    if op in ("canonical", "offer.signing_input"):
        ba = va.get("bytes") if isinstance(va, dict) else None
        bb = vb.get("bytes") if isinstance(vb, dict) else None
        if ba != bb:
            return False, "exact_bytes", f"bytes differ: {ba!r} vs {bb!r}"
        return True, "", ""

    if op == "offer.sign":
        siga, sigb = extract_signature(resp_a), extract_signature(resp_b)
        if siga is None or sigb is None or siga != sigb:
            return False, "signature", f"signatures differ: {siga!r} vs {sigb!r}"
        return True, "", ""

    if op == "directory.run":
        if not isinstance(va, dict) or not isinstance(vb, dict):
            return False, "value", "non-object directory.run value"
        if va.get("complete") is not vb.get("complete"):
            return False, "value", f"complete differs: {va.get('complete')!r} vs {vb.get('complete')!r}"
        if not unordered_exact_eq(va.get("candidates"), vb.get("candidates")):
            return False, "value", f"candidates differ: {va.get('candidates')!r} vs {vb.get('candidates')!r}"
        return True, "", ""

    if op == "evidence.assess":
        if not unordered_exact_eq(va, vb):
            return False, "value", f"evidence summaries differ: {va!r} vs {vb!r}"
        return True, "", ""

    if op == "case.evaluate":
        ra = va.get("result") if isinstance(va, dict) else None
        rb = vb.get("result") if isinstance(vb, dict) else None
        if ra != rb:
            return False, "value", f"result differs: {ra!r} vs {rb!r}"
        return True, "", ""

    if op in ("offer.check", "offer.verify"):
        if not isinstance(va, dict) or not isinstance(vb, dict):
            return False, "value", "non-object offer value"
        if va.get("kind") != vb.get("kind") or not strict_eq(va.get("body"), vb.get("body")):
            return False, "value", f"parsed offer differs: {va!r} vs {vb!r}"
        return True, "", ""

    return True, "", ""


def final_clock(now_init, steps):
    cur = now_init
    for st in steps:
        if isinstance(st, dict) and "now" in st:
            cur = st["now"]
    return cur


def final_trust(trust_init, steps):
    cur = trust_init
    for st in steps:
        if isinstance(st, dict) and "trust" in st:
            cur = st["trust"]
    return cur


def has_trust_step(steps):
    return any(isinstance(st, dict) and "trust" in st for st in steps)


def validate_handover_state(value):
    """Return an error for anything but the exact five-member successor state."""
    if not isinstance(value, dict):
        return "state is not an object"
    expected = {"records", "refused", "dropped", "floors", "unreadable"}
    if set(value) != expected:
        return f"state members differ: expected {sorted(expected)!r}, got {sorted(value)!r}"
    if not isinstance(value["records"], list) or not all(
        isinstance(record, str) and record for record in value["records"]
    ):
        return "records is not a list of nonempty strings"
    for name in ("refused", "unreadable"):
        if not isinstance(value[name], bool):
            return f"{name} is not a Boolean"
    entry_members = {"issuer", "role", "capability", "audience", "sequence"}
    for name in ("dropped", "floors"):
        entries = value[name]
        if not isinstance(entries, list):
            return f"{name} is not a list"
        for index, entry in enumerate(entries):
            if not isinstance(entry, dict) or set(entry) != entry_members:
                return f"{name}[{index}] does not have exactly the five key members"
            if any(not isinstance(entry[key], str) for key in entry_members - {"sequence"}):
                return f"{name}[{index}] has a non-text key member"
            if isinstance(entry["sequence"], bool) or not isinstance(entry["sequence"], int) or entry["sequence"] < 1:
                return f"{name}[{index}].sequence is not a positive integer"
    return ""


def original_ingests(steps):
    return [dict(st) for st in steps if isinstance(st, dict) and "ingest" in st]


def handover_checks(state, steps):
    """The export alone, each distinct original ingest, and all original ingests."""
    ingests = original_ingests(steps)
    first = {"handover": state}
    checks = [("export", [first])]
    seen = set()
    for st in ingests:
        if st["ingest"] not in seen:
            seen.add(st["ingest"])
            checks.append(("replay-step", [first, st]))
    if len(ingests) > 1:
        checks.append(("replay-all", [first] + ingests))
    return checks


def restart_baseline_steps(steps, successor_steps):
    """A handover has the same gap semantics as a restart before the same replay."""
    return steps + [{"restart": True}] + successor_steps[1:]


# ---------------------------------------------------------------------------
# Main runner logic
# ---------------------------------------------------------------------------
def parse_impl_arg(raw):
    if "=" not in raw:
        raise argparse.ArgumentTypeError(f"--impl must be NAME=COMMAND, got: {raw!r}")
    name, cmd = raw.split("=", 1)
    name = name.strip()
    cmd = cmd.strip()
    if not name or not cmd:
        raise argparse.ArgumentTypeError(f"--impl must have non-empty NAME and COMMAND: {raw!r}")
    return name, cmd


def discover_signers(impls, keys, signer_arg):
    supported = []
    probe_body = json.dumps({
        "profile": "WWAP-SERVICE/0.1",
        "issuer": "demo:service",
        "role": "service",
        "capability": "probe",
        "release": "v1",
        "audience": "demo",
        "sequence": 1,
        "expires": 2000000000,
        "transport": "HTTPS",
        "endpoint": "https://service.example/api",
        "terms": "t1",
        "proof": "p1",
        "effect": "observe",
        "sponsored": False,
        "rails": [],
    }, separators=(",", ":"))
    seed = keys["service_a"]["seed"]

    for proc in impls:
        cap_ops = None
        if isinstance(proc.capabilities, dict) and isinstance(proc.capabilities.get("operations"), list):
            cap_ops = proc.capabilities["operations"]
        if cap_ops is not None and "offer.sign" not in cap_ops:
            continue
        tok, resp = proc.call("offer.sign", {"raw": probe_body, "secret_key": seed})
        if tok and resp.get("status") == "ok":
            supported.append(proc)

    if signer_arg is None:
        return [supported[0]] if supported else []
    if signer_arg == "all":
        return supported
    for p in impls:
        if p.name == signer_arg:
            return [p]
    raise SystemExit(f"Unknown --signer: {signer_arg}")


def run_suite(args):
    fixtures_dir = Path(args.fixtures)
    keys_path = fixtures_dir / "KEYS.json"
    keys = json.loads(keys_path.read_text(encoding="utf-8"))["keys"]

    fixture_meta = []
    all_cases = []
    for fname in FIXTURE_FILES:
        fpath = fixtures_dir / fname
        if not fpath.exists():
            continue
        doc = json.loads(fpath.read_text(encoding="utf-8"))
        cases = doc.get("cases", [])
        if args.only:
            cases = [c for c in cases if c["id"].startswith(args.only)]
        fixture_meta.append({
            "file": fname,
            "sha256": sha256_file(fpath),
            "case_count": len(cases),
        })
        for c in cases:
            c_copy = dict(c)
            c_copy["_file"] = fname
            all_cases.append(c_copy)

    impls = [ImplProcess(name, cmd, timeout=args.timeout) for name, cmd in args.impl]
    cap_schema = json.loads(CAPABILITIES_SCHEMA_PATH.read_text(encoding="utf-8"))

    results = []
    disagreements = []
    handovers = []
    skipped = []
    unsupported_list = []
    runtime_unsup_ops = {p.name: set() for p in impls}
    runtime_unsup_qopts = {p.name: set() for p in impls}

    # Direction stats keyed by (signer_name_or_none, consumer_name).
    dir_stats = {}

    def get_dir(signer_name, consumer_name):
        key = (signer_name, consumer_name)
        if key not in dir_stats:
            dir_stats[key] = {
                "signer": signer_name,
                "consumer": consumer_name,
                "pass": 0,
                "fail": 0,
                "unsupported": 0,
                "open": 0,
                "handover_pass": 0,
                "handover_fail": 0,
                "handover_unsupported": 0,
            }
        return dir_stats[key]

    # Query and validate capabilities from each implementation without crashing on bad answers.
    impl_records = []
    for p in impls:
        tok, resp = p.call("capabilities", None)
        cap_error = None
        if not tok:
            cap_error = f"capabilities transport error: {resp}"
        elif resp.get("status") != "ok":
            cap_error = (
                f"capabilities returned status {resp.get('status')!r} "
                f"({resp.get('class') or resp.get('reason', '')})"
            )
        elif not isinstance(resp.get("value"), dict):
            cap_error = f"capabilities value is not a JSON object: {type(resp.get('value')).__name__}"
        else:
            errs = schema_validate(resp["value"], cap_schema)
            if errs:
                cap_error = "invalid capabilities declaration: " + "; ".join(errs[:5])
            else:
                p.capabilities = resp["value"]

        if cap_error is not None:
            d_cap = get_dir(None, p.name)
            d_cap["fail"] += 1
            results.append({
                "case_id": "capabilities",
                "file": "INTERFACE.md",
                "op": "capabilities",
                "kind": "positive",
                "clause": "INTERFACE.md, Operations",
                "signer": None,
                "impl": p.name,
                "outcome": "fail",
                "regression": None,
                "open_chosen": None,
                "response": resp if tok else None,
                "detail": cap_error,
            })

        raw_impl = p.capabilities.get("implementation") if isinstance(p.capabilities, dict) else None
        cap_impl = raw_impl if isinstance(raw_impl, dict) else {}
        ver = cap_impl.get("version")
        impl_records.append({
            "name": p.name,
            "version": str(ver) if isinstance(ver, str) and ver else "unknown",
            "vendor": cap_impl.get("vendor") if isinstance(cap_impl.get("vendor"), str) else None,
            "source_available": bool(cap_impl.get("source_available", False)),
            "source_reference": cap_impl.get("source_reference") if isinstance(cap_impl.get("source_reference"), str) else None,
            "command": p.command,
            "capabilities": p.capabilities,
            "independence_declaration": dict(args.declaration).get(p.name),
            "untested_operations": [],
            "untested_query_options": None,
        })

    signers = discover_signers(impls, keys, args.signer)
    sign_cache = {}

    try:
        for case in all_cases:
            cid = case["id"]
            op = case["op"]
            is_open = "open" in case
            needs_sign = contains_sign(case["input"])
            signer_list = signers if needs_sign else [None]

            if needs_sign and not signers:
                for p in impls:
                    skipped.append({"case_id": cid, "impl": p.name, "reason": "no implementation supports offer.sign"})
                    results.append({
                        "case_id": cid,
                        "file": case["_file"],
                        "op": op,
                        "kind": case["kind"],
                        "clause": case["clause"],
                        "signer": None,
                        "impl": p.name,
                        "outcome": "skipped",
                        "regression": case.get("regression"),
                        "open_chosen": None,
                        "response": None,
                        "detail": "no implementation supports offer.sign",
                    })
                continue

            for signer_proc in signer_list:
                sname = signer_proc.name if signer_proc is not None else None
                if needs_sign:
                    ok_sign, resolved_inp, is_ref = resolve_signs(case["input"], signer_proc, keys, sign_cache)
                    if not ok_sign:
                        for p in impls:
                            d = get_dir(sname, p.name)
                            if is_ref:
                                d["unsupported"] += 1
                                unsupported_list.append({"impl": p.name, "case_id": cid, "op": op, "reason": resolved_inp})
                                outcome = "unsupported"
                            else:
                                d["fail"] += 1
                                outcome = "fail"
                            results.append({
                                "case_id": cid,
                                "file": case["_file"],
                                "op": op,
                                "kind": case["kind"],
                                "clause": case["clause"],
                                "signer": sname,
                                "impl": p.name,
                                "outcome": outcome,
                                "regression": case.get("regression"),
                                "open_chosen": None,
                                "response": None,
                                "detail": resolved_inp,
                            })
                        continue
                else:
                    resolved_inp = resolve_pads(copy.deepcopy(case["input"]))

                per_impl_resp = {}
                per_impl_outcome = {}

                for p in impls:
                    d = get_dir(sname, p.name)
                    tok, resp = p.call(op, resolved_inp)
                    if not tok:
                        d["fail"] += 1
                        per_impl_outcome[p.name] = "fail"
                        results.append({
                            "case_id": cid,
                            "file": case["_file"],
                            "op": op,
                            "kind": case["kind"],
                            "clause": case["clause"],
                            "signer": sname,
                            "impl": p.name,
                            "outcome": "fail",
                            "regression": case.get("regression"),
                            "open_chosen": None,
                            "response": None,
                            "detail": trim_long(resp),
                        })
                        continue

                    per_impl_resp[p.name] = resp
                    safe_resp = trim_long(resp)
                    got_status = resp.get("status")

                    if is_open:
                        matched_spec = None
                        for alt in case["allow"]:
                            ok_m, _ = match_outcome(resp, alt, op)
                            if ok_m:
                                matched_spec = alt
                                break
                        if matched_spec is not None:
                            d["open"] += 1
                            per_impl_outcome[p.name] = "open"
                            chosen = {"status": got_status}
                            if "class" in resp:
                                chosen["class"] = resp["class"]
                            if "value" in resp:
                                chosen["value"] = trim_long(resp["value"])
                            results.append({
                                "case_id": cid,
                                "file": case["_file"],
                                "op": op,
                                "kind": case["kind"],
                                "clause": case["clause"],
                                "signer": sname,
                                "impl": p.name,
                                "outcome": "open",
                                "regression": case.get("regression"),
                                "open_chosen": chosen,
                                "response": safe_resp,
                                "detail": "",
                            })
                        elif got_status == "unsupported":
                            d["unsupported"] += 1
                            per_impl_outcome[p.name] = "unsupported"
                            _record_runtime_unsup(p.name, op, resolved_inp, runtime_unsup_ops, runtime_unsup_qopts)
                            reason_txt = trim_long(str(resp.get("reason", "")))
                            unsupported_list.append({
                                "impl": p.name,
                                "case_id": cid,
                                "op": op,
                                "reason": reason_txt,
                            })
                            results.append({
                                "case_id": cid,
                                "file": case["_file"],
                                "op": op,
                                "kind": case["kind"],
                                "clause": case["clause"],
                                "signer": sname,
                                "impl": p.name,
                                "outcome": "unsupported",
                                "regression": case.get("regression"),
                                "open_chosen": None,
                                "response": safe_resp,
                                "detail": reason_txt,
                            })
                        else:
                            d["fail"] += 1
                            per_impl_outcome[p.name] = "fail"
                            results.append({
                                "case_id": cid,
                                "file": case["_file"],
                                "op": op,
                                "kind": case["kind"],
                                "clause": case["clause"],
                                "signer": sname,
                                "impl": p.name,
                                "outcome": "fail",
                                "regression": case.get("regression"),
                                "open_chosen": None,
                                "response": safe_resp,
                                "detail": trim_long(f"response did not match any allowed outcome for open case: {safe_resp!r}"),
                            })
                    else:
                        exp = case["expect"]
                        if got_status == "unsupported" and exp.get("status") != "unsupported":
                            d["unsupported"] += 1
                            per_impl_outcome[p.name] = "unsupported"
                            _record_runtime_unsup(p.name, op, resolved_inp, runtime_unsup_ops, runtime_unsup_qopts)
                            reason_txt = trim_long(str(resp.get("reason", "")))
                            unsupported_list.append({
                                "impl": p.name,
                                "case_id": cid,
                                "op": op,
                                "reason": reason_txt,
                            })
                            results.append({
                                "case_id": cid,
                                "file": case["_file"],
                                "op": op,
                                "kind": case["kind"],
                                "clause": case["clause"],
                                "signer": sname,
                                "impl": p.name,
                                "outcome": "unsupported",
                                "regression": case.get("regression"),
                                "open_chosen": None,
                                "response": safe_resp,
                                "detail": reason_txt,
                            })
                        else:
                            ok_m, reason = match_outcome(resp, exp, op)
                            if ok_m:
                                d["pass"] += 1
                                per_impl_outcome[p.name] = "pass"
                                results.append({
                                    "case_id": cid,
                                    "file": case["_file"],
                                    "op": op,
                                    "kind": case["kind"],
                                    "clause": case["clause"],
                                    "signer": sname,
                                    "impl": p.name,
                                    "outcome": "pass",
                                    "regression": case.get("regression"),
                                    "open_chosen": None,
                                    "response": safe_resp,
                                    "detail": "",
                                })
                            else:
                                d["fail"] += 1
                                per_impl_outcome[p.name] = "fail"
                                results.append({
                                    "case_id": cid,
                                    "file": case["_file"],
                                    "op": op,
                                    "kind": case["kind"],
                                    "clause": case["clause"],
                                    "signer": sname,
                                    "impl": p.name,
                                    "outcome": "fail",
                                    "regression": case.get("regression"),
                                    "open_chosen": None,
                                    "response": safe_resp,
                                    "detail": trim_long(reason),
                                })

                # Cross-implementation comparison for this (case, signer).
                comparable = [
                    name for name, resp in per_impl_resp.items()
                    if per_impl_outcome.get(name) != "unsupported"
                ]
                if len(comparable) >= 2:
                    base_name = comparable[0]
                    base_resp = per_impl_resp[base_name]
                    for other_name in comparable[1:]:
                        agree, dkind, detail = compare_two_responses(op, base_resp, per_impl_resp[other_name])
                        if not agree:
                            disagreements.append({
                                "case_id": cid,
                                "signer": sname,
                                "kind": dkind,
                                "open_case": is_open,
                                "impls": {
                                    base_name: trim_long(base_resp),
                                    other_name: trim_long(per_impl_resp[other_name]),
                                },
                                "detail": trim_long(f"{base_name} vs {other_name}: {detail}"),
                            })

                # Directory handover for every directory.run case across pairs of implementations.
                if op == "directory.run" and len(impls) >= 2:
                    exp_status = None if is_open else case["expect"].get("status")
                    if exp_status in ("unsupported", "refused"):
                        continue
                    export_inp = {
                        "now": resolved_inp["now"],
                        "trust": resolved_inp["trust"],
                        "steps": resolved_inp["steps"],
                    }
                    f_now = final_clock(resolved_inp["now"], resolved_inp["steps"])
                    f_trust = final_trust(resolved_inp["trust"], resolved_inp["steps"])
                    exports = {}
                    for from_p in impls:
                        if per_impl_outcome.get(from_p.name) == "unsupported":
                            continue
                        etok, eresp = from_p.call("directory.export", export_inp)
                        exports[from_p.name] = (etok, eresp)

                    for from_p in impls:
                        if from_p.name not in exports:
                            continue
                        etok, eresp = exports[from_p.name]
                        src_resp = per_impl_resp.get(from_p.name)
                        for to_p in impls:
                            if to_p.name == from_p.name:
                                continue
                            d_ho = get_dir(from_p.name, to_p.name)
                            if not etok:
                                d_ho["handover_fail"] += 1
                                handovers.append({
                                    "case_id": cid,
                                    "signer": sname,
                                    "from_impl": from_p.name,
                                    "to_impl": to_p.name,
                                    "outcome": "fail",
                                    "detail": trim_long(f"directory.export transport error: {eresp}"),
                                })
                                continue
                            if eresp.get("status") == "unsupported":
                                d_ho["handover_unsupported"] += 1
                                runtime_unsup_ops[from_p.name].add("directory.export")
                                handovers.append({
                                    "case_id": cid,
                                    "signer": sname,
                                    "from_impl": from_p.name,
                                    "to_impl": to_p.name,
                                    "outcome": "unsupported",
                                    "detail": f"{from_p.name} does not support directory.export",
                                })
                                continue
                            state_error = None
                            if eresp.get("status") == "ok":
                                state_error = validate_handover_state(eresp.get("value"))
                            if eresp.get("status") != "ok" or state_error:
                                detail = f"invalid directory.export response: {trim_long(eresp)!r}"
                                if state_error:
                                    detail += f" ({state_error})"
                                d_ho["handover_fail"] += 1
                                handovers.append({
                                    "case_id": cid,
                                    "signer": sname,
                                    "from_impl": from_p.name,
                                    "to_impl": to_p.name,
                                    "outcome": "fail",
                                    "detail": trim_long(detail),
                                })
                                continue
                            if src_resp is None or src_resp.get("status") != "ok":
                                d_ho["handover_fail"] += 1
                                handovers.append({
                                    "case_id": cid,
                                    "signer": sname,
                                    "from_impl": from_p.name,
                                    "to_impl": to_p.name,
                                    "outcome": "fail",
                                    "detail": f"source {from_p.name} had no ok baseline to compare",
                                })
                                continue

                            ho_checks = handover_checks(eresp["value"], resolved_inp["steps"])

                            ho_outcome = "pass"
                            ho_detail = ""
                            ho_fail_resp = None
                            ho_baseline_resp = src_resp
                            ho_fail_phase = ""
                            for phase, steps_to_run in ho_checks:
                                baseline_resp = src_resp
                                if has_trust_step(resolved_inp["steps"]):
                                    baseline_inp = {
                                        "now": resolved_inp["now"],
                                        "trust": resolved_inp["trust"],
                                        "steps": restart_baseline_steps(resolved_inp["steps"], steps_to_run),
                                        "query": resolved_inp["query"],
                                    }
                                    btok, bresp = from_p.call("directory.run", baseline_inp)
                                    if not btok:
                                        ho_outcome = "fail"
                                        ho_detail = trim_long(f"predecessor restart transport error ({phase}): {bresp}")
                                        break
                                    if bresp.get("status") != "ok":
                                        ho_outcome = "fail"
                                        ho_detail = trim_long(f"predecessor had no ok restart baseline ({phase}): {bresp!r}")
                                        break
                                    baseline_resp = bresp
                                ho_baseline_resp = baseline_resp
                                ho_inp = {
                                    "now": f_now,
                                    "trust": f_trust,
                                    "steps": steps_to_run,
                                    "query": resolved_inp["query"],
                                }
                                htok, hresp = to_p.call("directory.run", ho_inp)
                                if not htok:
                                    ho_outcome = "fail"
                                    ho_detail = trim_long(f"receiver transport error ({phase}): {hresp}")
                                    break
                                if hresp.get("status") == "unsupported":
                                    ho_outcome = "unsupported"
                                    _record_runtime_unsup(to_p.name, "directory.run", ho_inp, runtime_unsup_ops, runtime_unsup_qopts)
                                    ho_detail = f"{to_p.name} returned unsupported on handover ({phase})"
                                    break
                                agree_ho, _, detail_ho = compare_two_responses("directory.run", baseline_resp, hresp)
                                if not agree_ho:
                                    ho_outcome = "fail"
                                    ho_detail = trim_long(f"{phase}: {detail_ho}")
                                    ho_fail_resp = hresp
                                    ho_fail_phase = phase
                                    break

                            if ho_outcome == "pass":
                                d_ho["handover_pass"] += 1
                                handovers.append({
                                    "case_id": cid,
                                    "signer": sname,
                                    "from_impl": from_p.name,
                                    "to_impl": to_p.name,
                                    "outcome": "pass",
                                    "detail": "",
                                })
                            elif ho_outcome == "unsupported":
                                d_ho["handover_unsupported"] += 1
                                handovers.append({
                                    "case_id": cid,
                                    "signer": sname,
                                    "from_impl": from_p.name,
                                    "to_impl": to_p.name,
                                    "outcome": "unsupported",
                                    "detail": ho_detail,
                                })
                            else:
                                d_ho["handover_fail"] += 1
                                handovers.append({
                                    "case_id": cid,
                                    "signer": sname,
                                    "from_impl": from_p.name,
                                    "to_impl": to_p.name,
                                    "outcome": "fail",
                                    "detail": ho_detail,
                                })
                                if ho_fail_resp is not None:
                                    disagreements.append({
                                        "case_id": cid,
                                        "signer": sname,
                                        "kind": "handover",
                                        "open_case": is_open,
                                        "impls": {
                                            f"{from_p.name} (baseline)": trim_long(ho_baseline_resp),
                                            f"{to_p.name} (from {from_p.name} {ho_fail_phase})": trim_long(ho_fail_resp),
                                        },
                                        "detail": trim_long(f"handover {from_p.name} -> {to_p.name} ({ho_fail_phase}): {ho_detail}"),
                                    })
    finally:
        for p in impls:
            p.close()

    # Compute per-program unsupported (untested) operations and query options.
    for rec, p in zip(impl_records, impls):
        cap = p.capabilities if isinstance(p.capabilities, dict) else None
        decl_ops = set(cap["operations"]) if (cap and isinstance(cap.get("operations"), list)) else None
        decl_qopts = (
            set(cap["query_requirements"])
            if (cap and isinstance(cap.get("query_requirements"), list))
            else None
        )
        obs_ops = runtime_unsup_ops[p.name]
        obs_qopts = runtime_unsup_qopts[p.name]
        rec["untested_operations"] = [
            op for op in ALL_OPERATIONS
            if (decl_ops is not None and op not in decl_ops) or (op in obs_ops)
        ]
        if decl_qopts is not None:
            rec["untested_query_options"] = [
                q for q in ALL_QUERY_OPTIONS
                if (q not in decl_qopts) or (q in obs_qopts)
            ]
        elif obs_qopts:
            rec["untested_query_options"] = [q for q in ALL_QUERY_OPTIONS if q in obs_qopts]
        else:
            rec["untested_query_options"] = None

    total_pass = sum(1 for r in results if r["outcome"] == "pass")
    total_fail = sum(1 for r in results if r["outcome"] == "fail")
    total_unsup = sum(1 for r in results if r["outcome"] == "unsupported")
    total_open = sum(1 for r in results if r["outcome"] == "open")
    open_cases = sum(1 for c in all_cases if "open" in c)
    total_skip = sum(1 for r in results if r["outcome"] == "skipped")
    ho_pass = sum(1 for h in handovers if h["outcome"] == "pass")
    ho_fail = sum(1 for h in handovers if h["outcome"] == "fail")
    ho_unsup = sum(1 for h in handovers if h["outcome"] == "unsupported")
    non_open_dis = sum(1 for d in disagreements if not d["open_case"])
    open_dis = sum(1 for d in disagreements if d["open_case"])

    # Stable direction ordering.
    directions = [dir_stats[k] for k in sorted(dir_stats.keys(), key=lambda x: ("" if x[0] is None else x[0], x[1]))]

    programs_without_pass = [
        p.name for p in impls
        if not any(r["impl"] == p.name and r["outcome"] == "pass" for r in results)
    ]
    directions_without_pass = []
    for d in directions:
        direct_total = d["pass"] + d["fail"] + d["unsupported"] + d["open"]
        ho_total = d["handover_pass"] + d["handover_fail"] + d["handover_unsupported"]
        if (
            (d["pass"] + d["handover_pass"] == 0 and (direct_total > 0 or ho_total > 0))
            or (direct_total > 0 and d["pass"] == 0)
            or (ho_total > 0 and d["handover_pass"] == 0)
        ):
            s_lbl = d["signer"] if d["signer"] is not None else "(unsigned)"
            directions_without_pass.append(f"{s_lbl} -> {d['consumer']}")

    open_exceeded = args.expect_open is not None and open_cases > args.expect_open
    nothing_examined = bool(programs_without_pass or directions_without_pass)
    exit_code = 0 if (
        total_fail == 0
        and ho_fail == 0
        and non_open_dis == 0
        and not open_exceeded
        and not nothing_examined
    ) else 1

    report = {
        "schema": "WWAA-EXAM-RESULT/0.1",
        "examiner": {
            "name": args.examiner,
            "tool": "conformance/independent-implementation/runners/run.py",
            "tool_version": TOOL_VERSION,
            "tool_digest": runner_digest(),
            "run_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
        "specification": {
            "revision": args.revision,
            "digest": specification_digest(),
            "profile": "WWAP-SERVICE/0.1",
            "auth_profile": "EXAM-ED25519/0.1",
        },
        "environment": {
            "os": platform.system(),
            "arch": platform.machine(),
            "python_version": platform.python_version(),
            "notes": f"timeout={args.timeout}s",
        },
        "implementations": impl_records,
        "inputs": {
            "fixtures": fixture_meta,
            "keys_sha256": sha256_file(keys_path),
            "signers": [s.name for s in signers],
            "filter_prefix": args.only,
            "expect_open": args.expect_open,
        },
        "summary": {
            "total_cases": len(all_cases),
            "pass": total_pass,
            "fail": total_fail,
            "unsupported": total_unsup,
            "open": total_open,
            "open_cases": open_cases,
            "skipped": total_skip,
            "disagreements": non_open_dis,
            "disagreements_open": open_dis,
            "handover_pass": ho_pass,
            "handover_fail": ho_fail,
            "handover_unsupported": ho_unsup,
            "programs_without_pass": programs_without_pass,
            "directions_without_pass": directions_without_pass,
            "exit_code": exit_code,
        },
        "directions": directions,
        "results": results,
        "disagreements": disagreements,
        "handovers": handovers,
        "skipped": skipped,
        "unsupported": unsupported_list,
        "limits": [
            "Synthetic test fixtures and public RFC 8032 test keys only.",
            "Single-host stdio examination; does not demonstrate operator or infrastructure independence (IIC-06).",
            "Sampling behavior cannot prove absence of faults.",
        ],
    }

    print_summary(report)

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Result written to {out_path}")

    return exit_code


def _record_runtime_unsup(impl_name, op, resolved_inp, runtime_unsup_ops, runtime_unsup_qopts):
    if op == "directory.run" and isinstance(resolved_inp, dict) and isinstance(resolved_inp.get("query"), dict):
        opt_keys = [
            k for k in resolved_inp["query"].keys()
            if k in ALL_QUERY_OPTIONS and k not in ("role", "capability", "audience")
        ]
        if opt_keys:
            for k in opt_keys:
                runtime_unsup_qopts[impl_name].add(k)
            return
    runtime_unsup_ops[impl_name].add(op)


def print_summary(report):
    print("Directions:")
    header = f"{'Signer/From':<14} {'Consumer/To':<14} {'Pass':>5} {'Fail':>5} {'Unsup':>5} {'Open':>5} {'HO-Ok':>5} {'HO-Fl':>5} {'HO-Un':>5}"
    print(header)
    print("-" * len(header))
    for d in report["directions"]:
        s = d["signer"] if d["signer"] is not None else "(unsigned)"
        print(
            f"{s:<14} {d['consumer']:<14} "
            f"{d['pass']:>5} {d['fail']:>5} {d['unsupported']:>5} {d['open']:>5} "
            f"{d['handover_pass']:>5} {d['handover_fail']:>5} {d['handover_unsupported']:>5}"
        )

    s = report["summary"]
    print()
    print(
        f"Summary: cases={s['total_cases']} pass={s['pass']} fail={s['fail']} "
        f"unsupported={s['unsupported']} open={s['open']} (open_cases={s['open_cases']}) skipped={s['skipped']} "
        f"disagreements={s['disagreements']} (open={s['disagreements_open']}) "
        f"handover_pass={s['handover_pass']} handover_fail={s['handover_fail']} "
        f"handover_unsupported={s['handover_unsupported']} exit={s['exit_code']}"
    )

    if s.get("programs_without_pass"):
        print(
            "\nNothing examined: program(s) passed no case: "
            + ", ".join(s["programs_without_pass"])
        )
    if s.get("directions_without_pass"):
        print(
            "\nNothing examined: direction(s) passed no case: "
            + ", ".join(s["directions_without_pass"])
        )

    expect_open = report["inputs"].get("expect_open")
    if expect_open is not None and s["open_cases"] > expect_open:
        print(
            f"\nOpen-case limit exceeded: {s['open_cases']} open case(s) exist, "
            f"--expect-open allows at most {expect_open}."
        )

    print("\nUntested (unsupported) by program:")
    for rec in report["implementations"]:
        ops = rec.get("untested_operations") or []
        qopts = rec.get("untested_query_options")
        ops_str = ", ".join(ops) if ops else "none"
        if qopts is None:
            q_str = "not declared in capabilities"
        elif qopts:
            q_str = ", ".join(qopts)
        else:
            q_str = "none"
        print(f"  {rec['name']}: operations={ops_str}; query_options={q_str}")

    fails = [r for r in report["results"] if r["outcome"] == "fail"]
    if fails:
        print(f"\nFailures ({len(fails)}):")
        for r in fails[:30]:
            print(f"  {r['case_id']} [{r['impl']} / signer={r['signer']}]: {r['detail']}")
        if len(fails) > 30:
            print(f"  ... and {len(fails) - 30} more")

    if report["disagreements"]:
        print(f"\nDisagreements ({len(report['disagreements'])}):")
        for dg in report["disagreements"][:30]:
            tag = "OPEN" if dg["open_case"] else "CONFLICT"
            print(f"  [{tag}] {dg['case_id']} ({dg['kind']}, signer={dg['signer']}): {dg['detail']}")
        if len(report["disagreements"]) > 30:
            print(f"  ... and {len(report['disagreements']) - 30} more")


def main():
    parser = argparse.ArgumentParser(description="Run WWAP-SERVICE/0.1 independent implementation examination.")
    parser.add_argument("--impl", action="append", required=True, type=parse_impl_arg,
                        help="Implementation as NAME=COMMAND (repeatable).")
    parser.add_argument("--signer", default=None,
                        help="Signer implementation name, or 'all' (default: first supporting offer.sign).")
    parser.add_argument("--only", default=None, help="Run only cases whose id starts with PREFIX.")
    parser.add_argument("--out", default=None, help="Write JSON examination result to PATH.")
    parser.add_argument("--timeout", type=float, default=5.0, help="Per-request timeout in seconds (default: 5.0).")
    parser.add_argument("--fixtures", default=str(DEFAULT_FIXTURES_DIR), help="Fixtures directory path.")
    parser.add_argument("--declaration", action="append", default=[], type=parse_impl_arg,
                        help="Independence declaration as NAME=FILE or address, copied into the result (repeatable).")
    parser.add_argument("--examiner", default="local-examiner", help="Examiner identifier for result report.")
    parser.add_argument("--revision", default="not named",
                        help="Name of the examined text, for example its commit. A level above L2 needs it.")
    parser.add_argument("--expect-open", type=int, default=None,
                        help="Fail if more than N open cases exist in the run.")
    args = parser.parse_args()
    sys.exit(run_suite(args))


if __name__ == "__main__":
    main()
