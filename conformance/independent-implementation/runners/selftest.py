#!/usr/bin/env python3
"""Self-test for conformance/independent-implementation/runners/run.py using tiny fake stub programs.

Checks the runner against planted faults and verifies every rule of the examination:
  1. good_a vs good_b across the full suite with --signer all --expect-open 0
  2. accepts everything
  3. wrong status
  4. crash
  5. silence (timeout)
  6. swapped candidate (including directory handover)
  7. unsupported operation and query options (counted as unsupported, printed per program)
  8. badly formed capabilities answers (schema-invalid and non-JSON)
  9. open-case divergence and --expect-open limit enforcement
 10. anonymous request ids (r-N) carrying no case, program or direction name
 11. handover replay catches a program that drops withdrawals from directory.export
 12. nothing examined fails when a program or direction passes no case
 13. refusal class difference is caught by compare_two_responses and run.py
 14. specification digest (6 normative files) and runner digest (runners/*.py)
 15. trust step in directory.run is handed over against a restart baseline
 16. long texts ($pad and pad_bytes) reach exact byte sizes and stay out of results
 17. SIG-005, SIG-006, DIR-066 and DIR-087 reject empty objects and empty strings/lists
 18. differential.py determinism, class comparison, generated forms and state exchange
 19. faults with successor states, complete source rereads and a key that is accepted later are caught

Also checks the runner's JSON output against examination-result.schema.json.
"""

import hashlib
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RUNNER_DIR = Path(__file__).resolve().parent
SUITE_DIR = RUNNER_DIR.parent
FIXTURES_DIR = SUITE_DIR / "fixtures"
RUN_PY = RUNNER_DIR / "run.py"
DIFF_PY = RUNNER_DIR / "differential.py"
CHECK_SCHEMAS_PY = RUNNER_DIR / "check_schemas.py"
RESULT_SCHEMA = SUITE_DIR / "examination-result.schema.json"

if str(RUNNER_DIR) not in sys.path:
    sys.path.insert(0, str(RUNNER_DIR))
import run as runner_mod  # noqa: E402

FIXTURE_FILES = [
    "canonical.json",
    "offer.json",
    "signature.json",
    "directory.json",
    "evidence.json",
    "cases.json",
]

ALL_QUERY_OPTIONS = list(runner_mod.ALL_QUERY_OPTIONS)


def fake_signature(body, secret_key):
    return 2 * hashlib.sha256((secret_key + "|" + json.dumps(body, sort_keys=True)).encode("utf-8")).hexdigest()


def fake_sign(raw_body, secret_key):
    """Deterministic fake 128-hex signature for self-testing the runner only."""
    try:
        obj = json.loads(raw_body)
    except Exception:
        return None
    if not isinstance(obj, dict):
        return None
    obj["signature"] = fake_signature(obj, secret_key)
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def resolve_stub_input(obj, keys):
    """Resolve $sign and $pad identically to how run.py resolves them with fake_sign."""
    if isinstance(obj, dict):
        if "$pad" in obj:
            return runner_mod.pad_after_brace(obj["$pad"]["text"], obj["$pad"]["bytes"])
        if "$sign" in obj:
            spec = obj["$sign"]
            signed = fake_sign(spec["body"], keys[spec["key"]]["seed"])
            patches = spec.get("patch")
            if patches:
                signed = runner_mod.apply_patches(signed, patches)
            return signed
        return {k: resolve_stub_input(v, keys) for k, v in obj.items()}
    if isinstance(obj, list):
        return [resolve_stub_input(item, keys) for item in obj]
    return obj


def input_digest(op, inp):
    raw = json.dumps([op, inp], ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _object_without_duplicates(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate member")
        obj[key] = value
    return obj


_SIGNER_CACHE = {}


def _public(body, signature):
    """The public key behind a signature of this test, or None when nothing here made it."""
    for key in json.loads((FIXTURES_DIR / "KEYS.json").read_text(encoding="utf-8"))["keys"].values():
        if signature == fake_signature(body, key["seed"]):
            return key["public_key"]
    if body.get("issuer") != "demo:witnessed":
        return None
    identity = json.dumps(body, sort_keys=True, separators=(",", ":"))
    cache_key = (identity, signature)
    if cache_key not in _SIGNER_CACHE:
        sys.path.insert(0, str(FIXTURES_DIR))
        from make import ed25519_sign, nine_keys, signing_input_bytes
        public = None
        for seed, candidate in nine_keys():
            if ed25519_sign(seed, signing_input_bytes(body))[1] == signature:
                public = candidate
                break
        _SIGNER_CACHE[cache_key] = public
    return _SIGNER_CACHE[cache_key]


def allowed(trust):
    """What a list lets a key sign for. An entry without capabilities stands for two that no list names."""
    return {(e["issuer"], e["public_key"], role, audience, capability) for e in trust for role in e["roles"] for audience in e["audiences"]
            for capability in [*e.get("capabilities", []), *([] if "capabilities" in e else ["*", "temporal-standing.examine"])]}


def stub_export_state(steps, initial_trust=None):
    state = {"records": [], "refused": False, "dropped": [], "floors": [], "unreadable": False}
    groups = {}
    signatures = {}
    current_trust = initial_trust or []

    def accepted(raw):
        body = json.loads(raw)
        signature = body.pop("signature")
        public = _public(body, signature)
        return public is None and body.get("issuer") != "demo:witnessed" or any(
            entry.get("public_key") == public and entry.get("issuer") == body.get("issuer")
            and body.get("role") in entry.get("roles", []) and body.get("audience") in entry.get("audiences", [])
            and body.get("capability") in entry.get("capabilities", [body.get("capability")])
            for entry in current_trust
        )

    def prune(identity):
        group = groups[identity]
        if len(group) <= 8:
            return
        group.sort(key=lambda raw: not accepted(raw))
        for raw in group[8:]:
            state["records"].remove(raw)
            body = json.loads(raw)
            entry = {name: body[name] for name in ("issuer", "role", "capability", "audience")} | {"sequence": body["sequence"]}
            if entry not in state["dropped"]:
                state["dropped"].append(entry)
        del group[8:]

    def add_record(raw, handed_over=False, delay_pruning=False):
        if raw in state["records"]:
            return
        try:
            body = json.loads(raw, object_pairs_hook=_object_without_duplicates)
            if not isinstance(body, dict) or "signature" not in body:
                raise ValueError("no signature")
        except (ValueError, TypeError):
            if handed_over:
                state["records"].append(raw)
                state["unreadable"] = True
            return
        if not handed_over and not accepted(raw):
            return
        signature = body.pop("signature")
        identity = json.dumps(body, sort_keys=True, separators=(",", ":"))
        seen = signatures.setdefault(identity, set())
        marker = json.dumps(signature, sort_keys=True)
        if marker in seen:
            return
        seen.add(marker)
        state["records"].append(raw)
        groups.setdefault(identity, []).append(raw)
        if not delay_pruning:
            prune(identity)
        key = tuple(body.get(name) for name in ("issuer", "role", "capability", "audience"))
        sequence = body.get("sequence")
        if type(sequence) is int:
            state["floors"] = [floor for floor in state["floors"]
                               if tuple(floor.get(name) for name in ("issuer", "role", "capability", "audience")) != key
                               or floor.get("sequence", 0) > sequence]

    def held_sequence(entry):
        names = ("issuer", "role", "capability", "audience")
        bodies = [json.loads(group[0]) for group in groups.values() if group]
        return max((body["sequence"] for body in bodies if all(body[name] == entry[name] for name in names)), default=0)

    for step in steps:
        if not isinstance(step, dict):
            continue
        if "trust" in step:
            if not allowed(step["trust"]) <= allowed(current_trust):
                state["refused"] = True
            current_trust = step["trust"]
        elif "handover" in step:
            handed = step["handover"]
            state["refused"] = handed["refused"]
            state["dropped"] = list(handed["dropped"])
            state["floors"] = list(handed["floors"])
            state["unreadable"] = handed["unreadable"]
            for raw in handed["records"]:
                add_record(raw, handed_over=True, delay_pruning=True)
            for identity in groups:
                prune(identity)
            unknown = [entry for entry in state["dropped"] if entry["sequence"] > held_sequence(entry)]
            state["dropped"] = [entry for entry in state["dropped"] if entry not in unknown]
            state["floors"].extend(entry for entry in unknown if entry not in state["floors"])
        elif "ingest" in step:
            add_record(step["ingest"])
        elif "all_sources" in step:
            state["refused"] = False
            state["dropped"] = []
            for raw in step["all_sources"]:
                add_record(raw)
    return state


def planted_export_state(mode, steps, initial_trust=None):
    value = stub_export_state(steps, initial_trust)
    if mode == "export_no_floors":
        del value["floors"]
    if mode == "export_refused_retired" and value["records"] and any("trust" in step for step in steps if isinstance(step, dict)):
        value["refused"] = True
    return value


def handover_key(now_val, trust, query, steps):
    original_steps = steps
    restarts = [index for index, step in enumerate(steps) if isinstance(step, dict) and "restart" in step]
    if restarts:
        split = restarts[-1]
        before, after = steps[:split], steps[split + 1:]
    elif runner_mod.has_trust_step(steps):
        before, after = steps, []
    else:
        before, after = None, None
    if before is not None:
        persisted = stub_export_state(before, trust)
        trust_at_restart = runner_mod.final_trust(trust, before)
        steps = [{"handover": persisted}] + after
        trust = trust_at_restart
    state = stub_export_state(steps, trust)
    state["records"] = sorted(state["records"])
    state["dropped"] = sorted(state["dropped"], key=lambda entry: json.dumps(entry, sort_keys=True))
    state["floors"] = sorted(state["floors"], key=lambda entry: json.dumps(entry, sort_keys=True))
    now_val = runner_mod.final_clock(now_val, original_steps)
    trust = runner_mod.final_trust(trust, original_steps) if before is None else runner_mod.final_trust(trust, after)
    raw = json.dumps([now_val, trust, query, state], ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def build_lookup_data(fixtures_dir):
    """Build serializable lookup tables indexed by (op, resolved_input) and handover key, never by request id."""
    keys = json.loads((fixtures_dir / "KEYS.json").read_text(encoding="utf-8"))["keys"]
    cases = {}
    by_exact = {}
    by_handover = {}
    for fname in FIXTURE_FILES:
        fpath = fixtures_dir / fname
        if not fpath.exists():
            continue
        doc = json.loads(fpath.read_text(encoding="utf-8"))
        for c in doc["cases"]:
            cid = c["id"]
            slim = {"id": cid, "op": c["op"]}
            if "open" in c:
                slim["open"] = c["open"]
                slim["allow"] = c["allow"]
            else:
                slim["expect"] = c["expect"]
            cases[cid] = slim
            resolved = resolve_stub_input(c["input"], keys)
            by_exact[input_digest(c["op"], resolved)] = cid
            if c["op"] == "directory.run" and c.get("expect", {}).get("status") == "ok":
                hkey = handover_key(resolved["now"], resolved["trust"], resolved["query"], resolved["steps"])
                lookup_cid = cid
                value = c["expect"].get("value", {})
                final_trust = runner_mod.final_trust(resolved["trust"], resolved["steps"])
                if runner_mod.has_trust_step(resolved["steps"]) and value.get("complete") is True and not value.get("candidates"):
                    query = resolved["query"]
                    accepted_issuers = query.get("issuers")
                    for raw in stub_export_state(resolved["steps"], resolved["trust"])["records"]:
                        try:
                            body = json.loads(raw)
                        except ValueError:
                            continue
                        relevant = (body.get("role") == query["role"] and body.get("capability") == query["capability"]
                                    and body.get("audience") == query["audience"]
                                    and (accepted_issuers is None or body.get("issuer") in accepted_issuers))
                        if relevant and not any(entry.get("issuer") == body.get("issuer") for entry in final_trust):
                            lookup_cid = cid + "-HO"
                            cases[lookup_cid] = json.loads(json.dumps(slim))
                            cases[lookup_cid]["expect"]["value"]["complete"] = False
                            break
                other_cid = by_handover.get(hkey)
                if other_cid is not None and other_cid != lookup_cid:
                    old_case = cases[other_cid]
                    new_case = cases[lookup_cid]
                    same_outcome = (old_case.get("expect") == new_case.get("expect")
                                    and old_case.get("allow") == new_case.get("allow"))
                    old_value = old_case.get("expect", {}).get("value", {})
                    new_value = new_case.get("expect", {}).get("value", {})
                    restart_pair = (old_value.get("candidates") == new_value.get("candidates")
                                    and old_value.get("complete") is not new_value.get("complete"))
                    if restart_pair:
                        by_handover[hkey] = other_cid if old_value.get("complete") is False else lookup_cid
                    elif not same_outcome:
                        raise ValueError(f"selftest handover key collision: {other_cid} and {lookup_cid}")
                else:
                    by_handover[hkey] = lookup_cid
    return {"cases": cases, "by_exact": by_exact, "by_handover": by_handover}


def load_case_lookup(fixtures_dir, cache_path=None):
    if cache_path and Path(cache_path).is_file():
        data = json.loads(Path(cache_path).read_text(encoding="utf-8"))
    else:
        data = build_lookup_data(fixtures_dir)
    return data["cases"], data["by_exact"], data["by_handover"]


def expected_response(req_id, case, inp, choose_alt=0):
    if "open" in case:
        alts = case["allow"]
        spec = alts[min(choose_alt, len(alts) - 1)]
    else:
        spec = case["expect"]
    st = spec["status"]
    resp = {"id": req_id, "status": st}
    if st == "ok":
        if case["op"] == "offer.sign":
            rec = fake_sign(inp["raw"], inp["secret_key"])
            resp["value"] = {"record": rec}
        elif case["op"] == "directory.export":
            resp["value"] = stub_export_state(inp["steps"], inp["trust"])
        else:
            resp["value"] = json.loads(json.dumps(spec.get("value", {})))
    elif st in ("refused", "unresolved"):
        resp["class"] = spec["class"][0]
        resp["reason"] = "stub expected refusal"
    elif st == "unsupported":
        resp["reason"] = "stub expected unsupported"
    return resp


def mini_directory_eval(steps, now_init, query, drop_withdrawals=False, do_export=False):
    """Minimal real directory state machine for testing handover replay (forget_wd model)."""
    expanded = []
    for st in steps:
        if "handover" in st:
            expanded += [{"ingest": raw, "source": "handover"} for raw in st["handover"]["records"]]
        elif "all_sources" in st:
            expanded += [{"ingest": raw, "source": "all"} for raw in st["all_sources"]]
        else:
            expanded.append(st)
    steps = expanded
    held = {}
    now = now_init
    for st in steps:
        if "now" in st:
            now = st["now"]
            continue
        if "restart" in st or "trust" in st:
            continue
        if "ingest" not in st:
            continue
        raw = st["ingest"]
        try:
            rec = json.loads(raw)
        except Exception:
            continue
        key = (rec["issuer"], rec["role"], rec["capability"], rec["audience"])
        seq = rec["sequence"]
        prev = held.get(key)
        if prev is None or seq > prev[0]:
            held[key] = (seq, rec, raw)
    if do_export:
        out = []
        for _, rec, raw in held.values():
            if drop_withdrawals and rec.get("withdrawn") is True and rec.get("profile") == "WWAP-SERVICE/0.1":
                continue
            out.append(raw)
        return {"records": out, "refused": False, "dropped": [], "floors": [], "unreadable": False}
    cands = []
    for _, rec, _ in held.values():
        if rec.get("withdrawn") is True:
            continue
        if rec.get("expires", 0) <= now:
            continue
        if rec["role"] != query["role"] or rec["capability"] != query["capability"] or rec["audience"] != query["audience"]:
            continue
        if rec.get("rails") == []:
            cands.append({
                "issuer": rec["issuer"],
                "sequence": rec["sequence"],
                "release": rec["release"],
                "settler": None,
                "settler_sequence": None,
                "rail": None,
                "sponsored": bool(rec.get("sponsored", False)),
            })
    return {"candidates": cands, "complete": True}


def run_stub(mode, fixtures_dir, log_path=None, cache_path=None):
    """Tiny stdio fake program implementing INTERFACE.md for selftest only.

    Finds fixture cases strictly by (op, input), never by request id.
    """
    if mode in ("nothing", "mini_dir", "mini_dir_forget", "accept_all", "echo_long"):
        cases_map, by_exact, by_handover = {}, {}, {}
    else:
        cases_map, by_exact, by_handover = load_case_lookup(fixtures_dir, cache_path)
    log_fh = open(log_path, "a", encoding="utf-8") if log_path else None
    try:
        for raw_line in sys.stdin:
            line = raw_line.strip()
            if not line:
                continue
            req = json.loads(line)
            rid = req["id"]
            op = req["op"]
            inp = req.get("input")

            if log_fh is not None:
                log_fh.write(json.dumps({"id": rid, "op": op}) + "\n")
                log_fh.flush()

            if op == "capabilities":
                if mode == "bad_cap_shape":
                    resp = {
                        "id": rid,
                        "status": "ok",
                        "value": {
                            "schema": "WRONG-SCHEMA/9.9",
                            "implementation": "not-an-object",
                        },
                    }
                    sys.stdout.write(json.dumps(resp) + "\n")
                    sys.stdout.flush()
                    continue
                if mode == "bad_cap_json":
                    sys.stdout.write("not valid json at all\n")
                    sys.stdout.flush()
                    continue

                ops = list(runner_mod.ALL_OPERATIONS)
                qopts = list(ALL_QUERY_OPTIONS)
                if mode == "unsupported_partial":
                    ops = [x for x in ops if x != "evidence.assess"]
                    qopts = [q for q in qopts if q not in ("paid", "settlers")]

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
                        "operations": ops,
                        "query_requirements": qopts,
                        "limits": ["Self-test stub only; not a protocol implementation."],
                    },
                }
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
                continue

            # Modeled on probes/nothing.py: answers everything except capabilities with unsupported.
            if mode == "nothing":
                resp = {"id": rid, "status": "unsupported", "reason": "none"}
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
                continue

            if mode == "unsigned_only" and op in ("offer.sign", "offer.verify", "directory.run", "directory.export"):
                resp = {"id": rid, "status": "unsupported", "reason": "unsigned only"}
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
                continue

            if mode == "diff_state" and op in ("directory.run", "directory.export"):
                if op == "directory.run":
                    value = {"candidates": [], "complete": True}
                else:
                    value = stub_export_state(inp["steps"], inp["trust"])
                resp = {"id": rid, "status": "ok", "value": value}
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
                continue

            # Mini real directory modes (good vs forget_wd modeled on probes/forget.py).
            if mode in ("mini_dir", "mini_dir_forget"):
                if op == "offer.sign":
                    rec = fake_sign(inp["raw"], inp["secret_key"])
                    resp = {"id": rid, "status": "ok", "value": {"record": rec}}
                elif op == "directory.export":
                    val = mini_directory_eval(
                        inp["steps"], inp["now"], None,
                        drop_withdrawals=(mode == "mini_dir_forget"), do_export=True,
                    )
                    resp = {"id": rid, "status": "ok", "value": val}
                elif op == "directory.run":
                    val = mini_directory_eval(inp["steps"], inp["now"], inp["query"], do_export=False)
                    resp = {"id": rid, "status": "ok", "value": val}
                else:
                    resp = {"id": rid, "status": "unsupported", "reason": "mini_dir"}
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
                continue

            # Look up exact case by (op, input).
            exact_key = input_digest(op, inp)
            cid = by_exact.get(exact_key, "")
            case = cases_map.get(cid) if cid else None

            # Handle internal offer.sign calls (probe or $sign resolution) not matching a fixture case.
            if case is None and op == "offer.sign":
                rec = fake_sign(inp["raw"], inp["secret_key"])
                if rec is None:
                    resp = {"id": rid, "status": "refused", "class": "MALFORMED", "reason": "stub cannot sign"}
                else:
                    resp = {"id": rid, "status": "ok", "value": {"record": rec}}
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
                continue

            # Handle handover directory.export calls.
            if case is None and op == "directory.export":
                resp = {"id": rid, "status": "ok", "value": planted_export_state(mode, inp["steps"], inp["trust"])}
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
                continue

            # Handle handover directory.run calls.
            handover_lookup = False
            if case is None and op == "directory.run":
                handover_lookup = True
                hkey = handover_key(inp["now"], inp["trust"], inp["query"], inp["steps"])
                cid = by_handover.get(hkey, "")
                if not cid:
                    base_steps = None
                    base_trust = inp["trust"]
                    if inp["steps"] and isinstance(inp["steps"][0], dict) and "handover" in inp["steps"][0]:
                        base_steps = [inp["steps"][0]]
                    else:
                        restarts = [index for index, step in enumerate(inp["steps"])
                                    if isinstance(step, dict) and "restart" in step]
                        if restarts:
                            split = restarts[-1]
                            before = inp["steps"][:split]
                            persisted = stub_export_state(before, inp["trust"])
                            base_trust = runner_mod.final_trust(inp["trust"], before)
                            base_steps = [{"handover": persisted}]
                    if base_steps is not None:
                        hkey = handover_key(inp["now"], base_trust, inp["query"], base_steps)
                        cid = by_handover.get(hkey, "")
                case = cases_map.get(cid) if cid else None

            # Planted fault modes.
            if mode == "crash" and cid == "OFF-001":
                sys.exit(2)

            if mode == "silence" and cid == "OFF-001":
                time.sleep(5.0)
                continue

            if mode == "accept_all":
                if op == "directory.export":
                    resp = {"id": rid, "status": "ok", "value": stub_export_state(inp["steps"], inp["trust"])}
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

            if mode == "unsupported_partial" and op == "evidence.assess":
                resp = {"id": rid, "status": "unsupported", "reason": "planted unsupported op"}
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
                continue

            if mode == "refuse_unsupported" and cid == "SYN-CLS":
                resp = {"id": rid, "status": "refused", "class": "UNSUPPORTED", "reason": "alt class"}
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
                continue

            if mode == "echo_long":
                text = inp.get("raw") or inp.get("record") or ""
                resp = {"id": rid, "status": "refused", "class": "MALFORMED", "reason": text}
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
                continue

            if mode == "check_pad_len" and op in ("offer.check", "offer.verify"):
                text = inp.get("raw") if op == "offer.check" else inp.get("record")
                blen = len(text.encode("utf-8"))
                if log_fh is not None:
                    log_fh.write(json.dumps({"op": op, "bytes": blen}) + "\n")
                    log_fh.flush()

            if mode == "empty_val" and cid in ("SIG-005", "SIG-006", "DIR-066", "DIR-087"):
                if cid == "SIG-005":
                    resp = {"id": rid, "status": "ok", "value": {}}
                elif cid == "SIG-006":
                    resp = {"id": rid, "status": "ok", "value": {"record": ""}}
                elif cid == "DIR-066":
                    resp = {"id": rid, "status": "ok", "value": {"records": []}}
                else:
                    resp = {"id": rid, "status": "ok", "value": {"records": [""]}}
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
                continue

            if case is None:
                resp = {"id": rid, "status": "refused", "class": "MALFORMED", "reason": f"unmatched {op}"}
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
                continue

            alt_idx = 1 if mode == "good_alt_open" else 0
            resp = expected_response(rid, case, inp, choose_alt=alt_idx)
            if op == "directory.export" and mode in ("export_no_floors", "export_refused_retired"):
                resp["value"] = planted_export_state(mode, inp["steps"], inp["trust"])

            if op == "directory.run" and resp.get("status") == "ok":
                first = inp["steps"][0] if inp["steps"] and isinstance(inp["steps"][0], dict) else {}
                handed = first.get("handover", {})
                if handover_lookup and handed.get("refused") and inp["query"].get("issuers") != []:
                    resp["value"]["complete"] = False
                ignored = ((mode == "ignore_floors" and handed.get("floors"))
                           or (mode == "ignore_dropped" and handed.get("dropped"))
                           or (mode == "ignore_unreadable" and handed.get("unreadable")))
                if ignored or mode == "ignore_later_key" and runner_mod.has_trust_step(inp["steps"]):
                    resp["value"]["complete"] = True
                if (mode == "all_sources_ends_floor" and handed.get("floors")
                        and any(isinstance(step, dict) and "all_sources" in step for step in inp["steps"])):
                    resp["value"]["complete"] = True

            if mode == "swapped_candidate" and op == "directory.run" and cid == "DIR-001":
                val = json.loads(json.dumps(resp["value"]))
                if val.get("candidates"):
                    val["candidates"][0]["issuer"] = "demo:swapped"
                resp["value"] = val

            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    finally:
        if log_fh is not None:
            log_fh.close()


def stub_cmd(mode, fdir, log_path=None, cache_path=None):
    parts = [sys.executable, __file__, "--stub", mode, "--fixtures", str(fdir)]
    if log_path is not None:
        parts.extend(["--log", str(log_path)])
    if cache_path is not None and Path(fdir) == FIXTURES_DIR:
        parts.extend(["--cache", str(cache_path)])
    return " ".join(parts)


_DEFAULT_CACHE = None


def invoke_runner(impl_a, impl_b, extra_args=None, out_path=None, fixtures_dir=None, timeout=30,
                  log_a=None, log_b=None):
    fdir = fixtures_dir or FIXTURES_DIR
    cmd = [
        sys.executable, str(RUN_PY),
        "--impl", f"{impl_a[0]}={stub_cmd(impl_a[1], fdir, log_a, _DEFAULT_CACHE)}",
        "--impl", f"{impl_b[0]}={stub_cmd(impl_b[1], fdir, log_b, _DEFAULT_CACHE)}",
        "--fixtures", str(fdir),
        "--timeout", str(timeout),
    ]
    if extra_args:
        cmd.extend(extra_args)
    if out_path:
        cmd.extend(["--out", str(out_path)])
    proc = subprocess.run(cmd, capture_output=True, text=True)
    data = json.loads(Path(out_path).read_text(encoding="utf-8")) if out_path and Path(out_path).exists() else None
    return proc.returncode, proc.stdout, proc.stderr, data


def make_temp_fixtures(tmp_dir, name, cases_by_file):
    fdir = tmp_dir / name
    fdir.mkdir()
    shutil.copy2(FIXTURES_DIR / "KEYS.json", fdir / "KEYS.json")
    for fname, cases in cases_by_file.items():
        doc = {
            "schema": "WWAA-IMPL-FIXTURES/0.1",
            "profile": "WWAP-SERVICE/0.1",
            "cases": cases,
        }
        (fdir / fname).write_text(json.dumps(doc), encoding="utf-8")
    return fdir


def find_case(fname, cid):
    doc = json.loads((FIXTURES_DIR / fname).read_text(encoding="utf-8"))
    for c in doc["cases"]:
        if c["id"] == cid:
            return c
    raise KeyError(cid)


def run_selftest():
    global _DEFAULT_CACHE
    total_tests = 19
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        cache_file = tmp_dir / "lookup_cache.json"
        cache_file.write_text(json.dumps(build_lookup_data(FIXTURES_DIR)), encoding="utf-8")
        _DEFAULT_CACHE = cache_file

        # 1. Two good stubs across the full suite with --signer all --expect-open 0.
        out_good = tmp_dir / "good.json"
        rc, stdout, stderr, data = invoke_runner(
            ("good_a", "good"), ("good_b", "good"),
            extra_args=["--signer", "all", "--expect-open", "0"], out_path=out_good,
        )
        assert rc == 0, f"Expected rc=0 for good_a vs good_b, got {rc}\n{stdout}\n{stderr}"
        s = data["summary"]
        assert s["fail"] == 0 and s["handover_fail"] == 0 and s["disagreements"] == 0, f"Unexpected failures: {s}"
        assert s["open_cases"] == 0, f"Expected no open case: {s}"
        assert s["handover_pass"] > 0, "Expected directory handovers to run and pass"
        assert s["programs_without_pass"] == [] and s["directions_without_pass"] == []
        reg_results = [r for r in data["results"] if r.get("regression")]
        assert len(reg_results) > 0, "Expected regression tags on results"
        assert "Untested (unsupported) by program:" in stdout
        chk = subprocess.run([sys.executable, str(CHECK_SCHEMAS_PY), str(RESULT_SCHEMA), str(out_good)],
                             capture_output=True, text=True)
        assert chk.returncode == 0, f"Result failed schema check:\n{chk.stdout}\n{chk.stderr}"
        print(f"PASS  1/{total_tests} good_a vs good_b (--signer all --expect-open 0): cases={s['total_cases']} pass={s['pass']} open_cases={s['open_cases']} ho_pass={s['handover_pass']} schema=OK")

        # 2. Fault: accepts everything.
        out_acc = tmp_dir / "accept_all.json"
        rc, _, _, data = invoke_runner(("good_a", "good"), ("bad", "accept_all"),
                                       extra_args=["--only", "OFF-0"], out_path=out_acc)
        assert rc != 0 and data["summary"]["fail"] > 0 and data["summary"]["disagreements"] > 0
        print(f"PASS  2/{total_tests} fault accept_all caught: fail={data['summary']['fail']} disagreements={data['summary']['disagreements']}")

        # 3. Fault: wrong status.
        out_ws = tmp_dir / "wrong_status.json"
        rc, _, _, data = invoke_runner(("good_a", "good"), ("bad", "wrong_status"),
                                       extra_args=["--only", "OFF-001"], out_path=out_ws)
        assert rc != 0 and data["summary"]["fail"] == 1 and data["summary"]["disagreements"] == 1
        assert any(d["kind"] == "status" for d in data["disagreements"])
        print(f"PASS  3/{total_tests} fault wrong_status caught: status fail and status disagreement recorded")

        # 4. Fault: crash.
        out_cr = tmp_dir / "crash.json"
        rc, _, _, data = invoke_runner(("good_a", "good"), ("bad", "crash"),
                                       extra_args=["--only", "OFF-00"], out_path=out_cr)
        assert rc != 0 and data["summary"]["fail"] == 1
        crash_res = [r for r in data["results"] if r["impl"] == "bad" and r["case_id"] == "OFF-001"][0]
        assert "exited unexpectedly" in crash_res["detail"]
        later_ok = [r for r in data["results"] if r["impl"] == "bad" and r["case_id"] == "OFF-002"][0]
        assert later_ok["outcome"] == "pass", "Runner did not recover after crash"
        print(f"PASS  4/{total_tests} fault crash caught and runner survived to run subsequent cases")

        # 5. Fault: silence (timeout).
        out_sil = tmp_dir / "silence.json"
        rc, _, _, data = invoke_runner(("good_a", "good"), ("bad", "silence"),
                                       extra_args=["--only", "OFF-00"], out_path=out_sil, timeout=10)
        assert rc != 0 and data["summary"]["fail"] == 1
        sil_res = [r for r in data["results"] if r["impl"] == "bad" and r["case_id"] == "OFF-001"][0]
        assert "timeout" in sil_res["detail"]
        later_ok = [r for r in data["results"] if r["impl"] == "bad" and r["case_id"] == "OFF-002"][0]
        assert later_ok["outcome"] == "pass", "Runner did not recover after timeout"
        print(f"PASS  5/{total_tests} fault silence caught with timeout and runner recovered for subsequent cases")

        # 6. Fault: swapped candidate in directory.run and handover.
        out_sw = tmp_dir / "swapped.json"
        rc, _, _, data = invoke_runner(("good_a", "good"), ("bad", "swapped_candidate"),
                                       extra_args=["--only", "DIR-001"], out_path=out_sw)
        assert rc != 0 and data["summary"]["fail"] >= 1 and data["summary"]["handover_fail"] >= 1
        assert any(d["kind"] == "value" for d in data["disagreements"])
        assert any(d["kind"] == "handover" for d in data["disagreements"])
        print(f"PASS  6/{total_tests} fault swapped_candidate caught: fail={data['summary']['fail']} handover_fail={data['summary']['handover_fail']} disagreements={data['summary']['disagreements']}")

        # 7. Unsupported op and query options: counted as unsupported and printed per program.
        unsup_fdir = make_temp_fixtures(tmp_dir, "unsup_fixtures", {
            "offer.json": [find_case("offer.json", "OFF-001")],
            "evidence.json": [find_case("evidence.json", "EVD-001")],
        })
        out_un = tmp_dir / "unsup.json"
        rc, stdout, _, data = invoke_runner(("good_a", "good"), ("partial", "unsupported_partial"),
                                            out_path=out_un, fixtures_dir=unsup_fdir)
        assert rc == 0 and data["summary"]["unsupported"] == 1 and data["summary"]["pass"] == 3, (rc, data["summary"])
        partial_rec = [r for r in data["implementations"] if r["name"] == "partial"][0]
        assert "evidence.assess" in partial_rec["untested_operations"]
        assert "paid" in partial_rec["untested_query_options"]
        assert "settlers" in partial_rec["untested_query_options"]
        assert "partial: operations=evidence.assess; query_options=settlers, paid" in stdout, stdout
        print(f"PASS  7/{total_tests} unsupported op and query options counted and printed per program")

        # 8. Badly formed capabilities answers (invalid schema shape and invalid JSON).
        out_bc1 = tmp_dir / "bad_cap_shape.json"
        rc, stdout, stderr, data = invoke_runner(("good_a", "good"), ("badcap", "bad_cap_shape"),
                                                 extra_args=["--only", "OFF-001"], out_path=out_bc1)
        assert rc != 0, f"Expected rc!=0 for bad_cap_shape\n{stdout}\n{stderr}"
        assert data["summary"]["fail"] == 1
        cap_fail = [r for r in data["results"] if r["impl"] == "badcap" and r["case_id"] == "capabilities"][0]
        assert cap_fail["outcome"] == "fail" and "invalid capabilities" in cap_fail["detail"]
        later_pass = [r for r in data["results"] if r["impl"] == "badcap" and r["case_id"] == "OFF-001"][0]
        assert later_pass["outcome"] == "pass", "Runner did not continue after bad capabilities shape"
        chk_bc = subprocess.run([sys.executable, str(CHECK_SCHEMAS_PY), str(RESULT_SCHEMA), str(out_bc1)],
                                capture_output=True, text=True)
        assert chk_bc.returncode == 0, f"bad_cap_shape report failed schema check:\n{chk_bc.stdout}"

        out_bc2 = tmp_dir / "bad_cap_json.json"
        rc, _, _, data = invoke_runner(("good_a", "good"), ("badjson", "bad_cap_json"),
                                       extra_args=["--only", "OFF-001"], out_path=out_bc2)
        assert rc != 0 and data["summary"]["fail"] == 1
        cap_fail2 = [r for r in data["results"] if r["impl"] == "badjson" and r["case_id"] == "capabilities"][0]
        assert cap_fail2["outcome"] == "fail" and "invalid JSON" in cap_fail2["detail"]
        later_pass2 = [r for r in data["results"] if r["impl"] == "badjson" and r["case_id"] == "OFF-001"][0]
        assert later_pass2["outcome"] == "pass", "Runner did not continue after non-JSON capabilities"
        print(f"PASS  8/{total_tests} badly formed capabilities (bad shape and non-JSON) reported as failures without crash")

        # 9. Open-case divergence and --expect-open limit enforcement.
        open_fdir = make_temp_fixtures(tmp_dir, "open_fixtures", {
            "canonical.json": [
                find_case("canonical.json", "CAN-001"),
                {
                    "id": "SYN-001",
                    "kind": "unresolved",
                    "clause": "selftest synthetic open case",
                    "quote": "selftest",
                    "op": "canonical",
                    "input": {"raw": '{"x":1}'},
                    "open": "Synthetic open case for testing --expect-open.",
                    "allow": [
                        {"status": "ok", "value": {"bytes": "7b2278223a317d"}},
                        {"status": "refused", "class": ["MALFORMED"]},
                    ],
                },
            ],
        })
        out_op0 = tmp_dir / "open_fail.json"
        rc, stdout, _, data = invoke_runner(("good_a", "good"), ("good_alt", "good_alt_open"),
                                            extra_args=["--expect-open", "0"], out_path=out_op0,
                                            fixtures_dir=open_fdir)
        assert rc != 0, f"Expected rc!=0 when 1 open case exceeds --expect-open 0\n{stdout}"
        assert data["summary"]["open_cases"] == 1 and data["summary"]["disagreements_open"] == 1
        assert "Open-case limit exceeded" in stdout

        out_op1 = tmp_dir / "open_ok.json"
        rc, _, _, data = invoke_runner(("good_a", "good"), ("good_alt", "good_alt_open"),
                                       extra_args=["--expect-open", "1"], out_path=out_op1,
                                       fixtures_dir=open_fdir)
        assert rc == 0 and data["summary"]["open_cases"] == 1 and data["summary"]["disagreements"] == 0
        print(f"PASS  9/{total_tests} --expect-open 0 fails on open cases and --expect-open 1 allows 1 open case")

        # 10. Point 1: Anonymous request ids (r-N) carry no case, program or direction name.
        log_a = tmp_dir / "ids_a.jsonl"
        log_b = tmp_dir / "ids_b.jsonl"
        ids_fdir = make_temp_fixtures(tmp_dir, "ids_fixtures", {
            "offer.json": [find_case("offer.json", "OFF-001")],
            "directory.json": [find_case("directory.json", "DIR-001")],
        })
        out_ids = tmp_dir / "ids.json"
        rc, _, _, data = invoke_runner(("alpha", "good"), ("beta", "good"),
                                       extra_args=["--signer", "all"], out_path=out_ids,
                                       fixtures_dir=ids_fdir, log_a=log_a, log_b=log_b)
        assert rc == 0
        id_re = re.compile(r"^r-[0-9]+$")
        seen_ids = []
        for lpath in (log_a, log_b):
            for raw_entry in lpath.read_text(encoding="utf-8").splitlines():
                rec = json.loads(raw_entry)
                seen_ids.append(rec["id"])
                assert id_re.match(rec["id"]), f"Request id leaked metadata: {rec['id']!r}"
        assert len(seen_ids) >= 10
        assert {r["case_id"] for r in data["results"]} == {"OFF-001", "DIR-001"}
        assert all(h["case_id"] == "DIR-001" for h in data["handovers"])
        print(f"PASS 10/{total_tests} all {len(seen_ids)} request ids match r-N while results still name cases")

        # 11. Point 2: Handover replay catches a program that drops withdrawals from export (forget.py model).
        out_ho_ok = tmp_dir / "ho_ok.json"
        rc, stdout, _, data = invoke_runner(("good_a", "mini_dir"), ("good_b", "mini_dir"),
                                            extra_args=["--only", "DIR-023"], out_path=out_ho_ok)
        assert rc == 0 and data["summary"]["handover_pass"] == 2 and data["summary"]["handover_fail"] == 0, stdout

        out_ho_forget = tmp_dir / "ho_forget.json"
        rc, stdout, _, data = invoke_runner(("good_a", "mini_dir"), ("forget", "mini_dir_forget"),
                                            extra_args=["--only", "DIR-023"], out_path=out_ho_forget)
        assert rc == 1, f"Expected rc=1 when forget drops withdrawal from export:\n{stdout}"
        assert data["summary"]["fail"] == 0, "Direct DIR-023 should pass; handover replay must catch forget"
        assert data["summary"]["handover_fail"] >= 1, data["summary"]
        assert any(d["kind"] == "handover" for d in data["disagreements"])
        print(f"PASS 11/{total_tests} handover replay caught withdrawal-dropping export (handover_fail={data['summary']['handover_fail']})")

        # 12. Point 3: Nothing examined fails when a program or direction passes no case (nothing.py model).
        out_nothing = tmp_dir / "nothing.json"
        rc, stdout, _, data = invoke_runner(("good_a", "good"), ("nothing", "nothing"),
                                            extra_args=["--only", "OFF-001"], out_path=out_nothing)
        assert rc == 1 and data["summary"]["exit_code"] == 1
        assert "nothing" in data["summary"]["programs_without_pass"]
        assert any("nothing" in d for d in data["summary"]["directions_without_pass"])
        assert "Nothing examined" in stdout, stdout

        # Program passes unsigned case (OFF-001) but passes 0 in signed direction (good_a -> unsigned_only).
        dir_fdir = make_temp_fixtures(tmp_dir, "dir_none_fixtures", {
            "offer.json": [find_case("offer.json", "OFF-001")],
            "directory.json": [find_case("directory.json", "DIR-001")],
        })
        out_dir_none = tmp_dir / "dir_none.json"
        rc, stdout, _, data = invoke_runner(("good_a", "good"), ("uonly", "unsigned_only"),
                                            out_path=out_dir_none, fixtures_dir=dir_fdir)
        assert rc == 1 and data["summary"]["exit_code"] == 1
        assert data["summary"]["programs_without_pass"] == []
        assert "good_a -> uonly" in data["summary"]["directions_without_pass"]
        assert "Nothing examined: direction(s) passed no case:" in stdout, stdout
        print(f"PASS 12/{total_tests} nothing-examined fails when a program or direction passes no case")

        # 13. Point 4: Refusal class difference caught in compare_two_responses and run.py.
        same_cls, _, _ = runner_mod.compare_two_responses(
            "offer.check",
            {"status": "refused", "class": "MALFORMED"},
            {"status": "refused", "class": "MALFORMED"},
        )
        diff_cls, dkind, _ = runner_mod.compare_two_responses(
            "offer.check",
            {"status": "refused", "class": "MALFORMED"},
            {"status": "refused", "class": "UNSUPPORTED"},
        )
        assert same_cls is True and diff_cls is False and dkind == "class"

        cls_fdir = make_temp_fixtures(tmp_dir, "cls_fixtures", {
            "offer.json": [
                find_case("offer.json", "OFF-001"),
                {
                    "id": "SYN-CLS",
                    "kind": "negative",
                    "clause": "selftest class diff",
                    "quote": "selftest",
                    "op": "offer.check",
                    "input": {"raw": '{"profile":"WWAP-OTHER/0.1"}'},
                    "expect": {"status": "refused", "class": ["MALFORMED", "UNSUPPORTED"]},
                },
            ],
        })
        out_cls = tmp_dir / "cls_diff.json"
        rc, stdout, _, data = invoke_runner(("good_a", "good"), ("alt_cls", "refuse_unsupported"),
                                            out_path=out_cls, fixtures_dir=cls_fdir)
        assert rc == 1 and data["summary"]["fail"] == 0 and data["summary"]["disagreements"] == 1, (rc, data["summary"])
        assert any(d["kind"] == "class" and d["case_id"] == "SYN-CLS" for d in data["disagreements"])
        print(f"PASS 13/{total_tests} refusal class difference caught by compare_two_responses and run.py")

        # 14. Point 5: Specification digest (6 files with repo-relative paths) and runner digest.
        spec_d = runner_mod.specification_digest()
        run_d = runner_mod.runner_digest()
        assert spec_d and spec_d.startswith("sha256:") and len(spec_d) == 71
        assert run_d and run_d.startswith("sha256:") and len(run_d) == 71
        assert len(runner_mod.SPEC_FILES) == 6
        assert "docs/proposals/service-discovery/README.md" in runner_mod.SPEC_FILES
        assert "docs/proposals/independent-implementation/README.md" in runner_mod.SPEC_FILES
        assert "conformance/independent-implementation/INTERFACE.md" in runner_mod.SPEC_FILES
        assert "docs/proposals/service-discovery/vectors.json" in runner_mod.SPEC_FILES
        good_data = json.loads(out_good.read_text(encoding="utf-8"))
        assert good_data["specification"]["digest"] == spec_d
        assert good_data["examiner"]["tool_digest"] == run_d
        # Result without tool_digest is refused by schema validator.
        no_digest = json.loads(out_good.read_text(encoding="utf-8"))
        del no_digest["examiner"]["tool_digest"]
        bad_path = tmp_dir / "no_tool_digest.json"
        bad_path.write_text(json.dumps(no_digest), encoding="utf-8")
        chk_bad = subprocess.run([sys.executable, str(CHECK_SCHEMAS_PY), str(RESULT_SCHEMA), str(bad_path)],
                                 capture_output=True, text=True)
        assert chk_bad.returncode != 0, "check_schemas.py accepted result missing tool_digest"
        import matrix as matrix_mod
        row_dir = {"id": "SELFTEST", "operations": ["directory.run"]}
        matrix_mod.passed(good_data, "good.json", row_dir, {"good_a", "good_b"})
        matrix_mod.exchanged(good_data, row_dir, {"good_a", "good_b"})
        for bad_ex in (
            {k: v for k, v in good_data["examiner"].items() if k != "tool_digest"},
            dict(good_data["examiner"], tool_digest="sha256:" + "0" * 64),
        ):
            try:
                matrix_mod.passed(dict(good_data, examiner=bad_ex), "bad.json", row_dir, {"good_a", "good_b"})
                raise AssertionError("matrix.passed accepted bad tool_digest")
            except ValueError:
                pass
        print(f"PASS 14/{total_tests} specification_digest (6 files) and runner_digest checked and enforced")

        # 15. Trust-step handover uses a predecessor restart baseline.
        dir_doc = json.loads((FIXTURES_DIR / "directory.json").read_text(encoding="utf-8"))
        trust_case = next(c for c in dir_doc["cases"] if c["op"] == "directory.run" and runner_mod.has_trust_step(c["input"]["steps"]))
        trust_fdir = make_temp_fixtures(tmp_dir, "trust_fixtures", {
            "directory.json": [find_case("directory.json", "DIR-001"), trust_case],
        })
        log_ta = tmp_dir / "trust_a.jsonl"
        out_trust = tmp_dir / "trust.json"
        rc, stdout, _, data = invoke_runner(("good_a", "good"), ("good_b", "good"),
                                            out_path=out_trust, fixtures_dir=trust_fdir, log_a=log_ta)
        assert rc == 0, stdout
        assert data["summary"]["handover_pass"] == 4
        trust_entries = [h for h in data["handovers"] if h["case_id"] == trust_case["id"]]
        assert len(trust_entries) == 2 and all(h["outcome"] == "pass" for h in trust_entries)
        export_calls = [json.loads(line) for line in log_ta.read_text(encoding="utf-8").splitlines() if json.loads(line)["op"] == "directory.export"]
        assert len(export_calls) == 2, f"Expected directory.export for both cases, got {len(export_calls)}"
        print(f"PASS 15/{total_tests} trust-step case handed over against restart baseline ({trust_case['id']})")

        # 16. Point 7: Long texts ($pad and pad_bytes) reach exact 1 MiB / 1 MiB + 1 bytes and stay out of results.
        off_doc = json.loads((FIXTURES_DIR / "offer.json").read_text(encoding="utf-8"))
        sig_doc = json.loads((FIXTURES_DIR / "signature.json").read_text(encoding="utf-8"))
        pad_off_cases = [c for c in off_doc["cases"] if c.get("regression") == "XD-041"][:2]
        pad_sig_cases = [c for c in sig_doc["cases"] if c.get("regression") == "XD-041"][:2]
        pad_fdir = make_temp_fixtures(tmp_dir, "pad_fixtures", {
            "offer.json": pad_off_cases,
            "signature.json": pad_sig_cases,
        })
        log_pad = tmp_dir / "pad_len.jsonl"
        out_pad = tmp_dir / "pad_ok.json"
        rc, stdout, _, data = invoke_runner(("good_a", "check_pad_len"), ("good_b", "good"),
                                            out_path=out_pad, fixtures_dir=pad_fdir, log_a=log_pad)
        assert rc == 0, stdout
        seen_lens = [json.loads(line)["bytes"] for line in log_pad.read_text(encoding="utf-8").splitlines() if "bytes" in json.loads(line)]
        assert seen_lens.count(1048576) == 2 and seen_lens.count(1048577) == 2, seen_lens

        out_echo = tmp_dir / "pad_echo.json"
        rc, _, _, _ = invoke_runner(("good_a", "good"), ("echolong", "echo_long"),
                                    out_path=out_echo, fixtures_dir=pad_fdir)
        assert rc != 0
        raw_out = out_echo.read_text(encoding="utf-8")
        assert len(raw_out) < 100000, f"Result JSON held long text ({len(raw_out)} bytes)"
        assert "[truncated," in raw_out
        # A long answer has to be read in blocks. Byte by byte, 8 MiB take longer than the time limit.
        long_prog = tmp_dir / "long_prog.py"
        long_prog.write_text(
            "import json,sys\n"
            "for line in sys.stdin: print(json.dumps({'id': json.loads(line)['id'], 'status': 'ok', 'value': 'a' * 8388608}), flush=True)\n",
            encoding="utf-8",
        )
        long_impl = runner_mod.ImplProcess("long", f"{sys.executable} {long_prog}")
        long_ok, long_answer = long_impl.call("capabilities")
        long_impl.close()
        assert long_ok and len(long_answer["value"]) == 8388608, long_answer
        print(f"PASS 16/{total_tests} $pad and pad_bytes produced exact 1048576/1048577 bytes and results stayed compact ({len(raw_out)} bytes)")

        # 17. Point 8: Empty expectations on SIG-005, SIG-006, DIR-066, DIR-087 reject empty values.
        emp_fdir = make_temp_fixtures(tmp_dir, "emp_fixtures", {
            "signature.json": [find_case("signature.json", "SIG-005"), find_case("signature.json", "SIG-006")],
            "directory.json": [find_case("directory.json", "DIR-066"), find_case("directory.json", "DIR-087")],
        })
        out_emp = tmp_dir / "emp_fail.json"
        rc, _, _, data = invoke_runner(("good_a", "good"), ("empty", "empty_val"),
                                       out_path=out_emp, fixtures_dir=emp_fdir)
        assert rc == 1
        failed_ids = {r["case_id"] for r in data["results"] if r["impl"] == "empty" and r["outcome"] == "fail"}
        assert failed_ids == {"SIG-005", "SIG-006", "DIR-066", "DIR-087"}, failed_ids
        print(f"PASS 17/{total_tests} SIG-005, SIG-006, DIR-066 and DIR-087 rejected empty objects/strings/lists")

        # 18. Point 9: differential.py determinism, class diff, and new generated forms.
        import differential as diff_mod

        class _Dummy:
            def call(self, op, inp):
                return True, {"id": "r-1", "status": "refused", "class": "MALFORMED", "reason": "d"}

        cas_doc = json.loads((FIXTURES_DIR / "cases.json").read_text(encoding="utf-8"))
        slugs = {c["input"]["slug"]: c["input"]["facts"] for c in cas_doc["cases"] if c["clause"].endswith("examples.MATCH")}
        s1 = [diff_mod.requests(rng, [_Dummy()], slugs) for rng in [random.Random(42)] for _ in range(15)]
        s2 = [diff_mod.requests(rng, [_Dummy()], slugs) for rng in [random.Random(42)] for _ in range(15)]
        assert s1 == s2, "differential.py is not deterministic for a fixed seed"

        rng = random.Random(1)
        # Exercise each generator directly with the seeded RNG so selftest stays fast while verifying all new forms.
        parts = []
        for _ in range(600):
            parts.append(diff_mod.offer(rng, "demo:service", 1, wild=True))
        for _ in range(250):
            parts.append(diff_mod.evidence(rng))
            parts.append(diff_mod.comparison(rng, slugs))
            parts.append(diff_mod.trust(rng))
            parts.append(diff_mod.nested_json(rng))
        for _ in range(10):
            parts.append(diff_mod.directory(rng, [_Dummy()]))
            parts.append(diff_mod.presigned(rng, diff_mod.offer(rng, "demo:service", 2, wild=False)))
        parts.append(diff_mod.retire_steps(rng))
        parts.extend(diff_mod.accept_steps(rng) for _ in range(10))
        parts.append(diff_mod.initial_handover(rng))

        class _Signer:
            def call(self, op, inp):
                return True, {"id": "r-1", "status": "ok", "value": {"record": fake_sign(inp["raw"], inp["secret_key"])}}

        for _ in range(20):
            steps = diff_mod.witnessed(rng, [_Signer()])
            assert len([step for step in steps if "ingest" in step]) <= 8
        parts.append({"handover": diff_mod.initial_handover(rng)})
        # Verify rare ~1 MiB padding triggers on seeded RNG.
        padded_seen = any(len(diff_mod.maybe_pad_limit(rng, '{"a":1}')) >= 1048576 for _ in range(1000))
        assert padded_seen, "differential.py maybe_pad_limit did not generate ~1 MiB record"
        blob = "\n".join(json.dumps(x) for x in parts)
        assert any(t in blob for t in ("[2001:db8", "[::1]", "[fe80:")), "differential.py did not generate IPv6"
        assert any(t in blob for t in (":0443", ":08", ":00")), "differential.py did not generate leading-zero port"
        assert any(t in blob for t in ("/%20", "/%2f", "/%2F", "/%41", "/%2g", "/%ZZ", "/%2\"", "/%\"")), "differential.py did not generate % path"
        assert any(t in blob for t in ("a!b.example", "a~b.example", "a$b.example", "a,b.example")), "differential.py did not generate host with other chars"
        for token in ("censored", '"raw"', "WWAP-SERVICE/00.1", "WWAP-SERVICE/1..2",
                      '"capabilities"', '"exponent"', '"proof_policy"', '"finality"', '"trust"', '"handover"',
                      '"floors"', '"dropped"', '"unreadable"', '"all_sources"', "[" * 63):
            assert token in blob, f"differential.py did not generate form: {token!r}"

        # Verify differential.py uses compare_two_responses to catch refusal class differences.
        prog = tmp_dir / "cls_prog.py"
        prog.write_text(
            "import json,sys\n"
            "for line in sys.stdin: print(json.dumps({'id': json.loads(line)['id'], 'status': 'refused', 'class': sys.argv[1]}), flush=True)\n",
            encoding="utf-8",
        )
        d_same = subprocess.run([
            sys.executable, str(DIFF_PY), "--count", "10", "--show", "0", "--seed", "3",
            "--impl", f"a={sys.executable} {prog} MALFORMED",
            "--impl", f"b={sys.executable} {prog} MALFORMED",
        ], capture_output=True, text=True)
        d_diff = subprocess.run([
            sys.executable, str(DIFF_PY), "--count", "10", "--show", "0", "--seed", "3",
            "--impl", f"a={sys.executable} {prog} MALFORMED",
            "--impl", f"b={sys.executable} {prog} UNSUPPORTED",
        ], capture_output=True, text=True)
        assert d_same.returncode == 0 and d_diff.returncode == 1

        state_diff = tmp_dir / "state_differential.json"
        d_state = subprocess.run([
            sys.executable, str(DIFF_PY), "--count", "100", "--show", "0", "--seed", "1",
            "--impl", f"a={stub_cmd('diff_state', FIXTURES_DIR)}",
            "--impl", f"b={stub_cmd('diff_state', FIXTURES_DIR)}",
            "--out", str(state_diff),
        ], capture_output=True, text=True)
        state_report = json.loads(state_diff.read_text(encoding="utf-8"))
        assert d_state.returncode == 0, d_state.stdout + d_state.stderr
        assert state_report["handover_checks"] > 0
        print(f"PASS 18/{total_tests} differential.py determinism, generated forms and {state_report['handover_checks']} state handovers verified")

        # 19. Complete successor state and source-reread faults.
        fault_cases = (
            ("ignore_floors", "DIR-247"),
            ("ignore_unreadable", "DIR-258"),
            ("ignore_dropped", "DIR-255"),
            ("export_no_floors", "DIR-247"),
            ("export_refused_retired", "DIR-144"),
            ("all_sources_ends_floor", "DIR-248"),
            ("ignore_later_key", "DIR-292"),
        )
        for mode, prefix in fault_cases:
            out_fault = tmp_dir / (mode + ".json")
            rc, stdout, _, data = invoke_runner(("good_a", "good"), ("bad", mode),
                                               extra_args=["--only", prefix], out_path=out_fault)
            assert rc != 0 and (data["summary"]["fail"] or data["summary"]["handover_fail"]), (mode, stdout, data["summary"])
        print(f"PASS 19/{total_tests} {len(fault_cases)} faults with successor states, source rereads and later keys caught")

    print(f"\nAll {total_tests} self-test checks passed.")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--stub":
        mode_arg = sys.argv[2]
        fdir_arg = FIXTURES_DIR
        log_arg = None
        cache_arg = None
        idx = 3
        while idx < len(sys.argv):
            if sys.argv[idx] == "--fixtures" and idx + 1 < len(sys.argv):
                fdir_arg = Path(sys.argv[idx + 1])
                idx += 2
            elif sys.argv[idx] == "--log" and idx + 1 < len(sys.argv):
                log_arg = sys.argv[idx + 1]
                idx += 2
            elif sys.argv[idx] == "--cache" and idx + 1 < len(sys.argv):
                cache_arg = sys.argv[idx + 1]
                idx += 2
            else:
                idx += 1
        run_stub(mode_arg, fdir_arg, log_arg, cache_arg)
    else:
        run_selftest()
