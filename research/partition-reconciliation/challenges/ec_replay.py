"""Synthetic EC-01 and EC-04 replay. Python 3.10+; no network or payment code."""

import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def fixtures():
    return json.loads((HERE / "fixtures.json").read_text(encoding="utf-8"))


def encode(row):
    return json.dumps(row, sort_keys=True, separators=(",", ":"))


def stamp(utc):
    return datetime.strptime(utc, "%Y-%m-%dT%H:%M:%SZ")


class History:
    """One authorized source and one object per replica, with local arrival order."""

    def __init__(self, path, scope):
        self.scope = scope
        self.db = sqlite3.connect(path)
        self.db.execute("""CREATE TABLE IF NOT EXISTS events (
            arrival INTEGER PRIMARY KEY, scope TEXT, pos INTEGER, id TEXT, body TEXT,
            UNIQUE(scope,pos), UNIQUE(scope,id))""")

    def close(self):
        self.db.close()

    def receive(self, row):
        with self.db:
            existing = self.db.execute(
                "SELECT body FROM events WHERE scope=? AND (pos=? OR id=?)",
                (self.scope, row["pos"], row["id"]),
            ).fetchall()
            if existing:
                if existing != [(encode(row),)]:
                    raise ValueError("conflicting identity or source position")
                return
            self.db.execute("INSERT INTO events(scope,pos,id,body) VALUES (?,?,?,?)",
                            (self.scope, row["pos"], row["id"], encode(row)))

    def export(self):
        return [json.loads(b) for (b,) in self.db.execute(
            "SELECT body FROM events WHERE scope=? ORDER BY arrival", (self.scope,)
        )]

    def query(self, cut, valid_day):
        rows = [r for r in self.export() if r["pos"] <= cut]
        if sorted(r["pos"] for r in rows) != list(range(1, cut + 1)):
            return {"state": "GAP"}
        claims = {r["id"]: r for r in rows if r["kind"] == "claim"}
        live = {key for key, r in claims.items() if r["valid_from"] <= valid_day}
        masked = set()
        for r in rows:
            if r["kind"] == "supersedes":
                if r["old"] not in claims or r["new"] not in claims:
                    return {"state": "GAP"}
                if r["new"] in live:
                    masked.add(r["old"])
        tips = live - masked
        if len(tips) != 1:
            return {"state": "REVIEW", "tips": sorted(tips)}
        key = tips.pop()
        witnesses = sorted(r["id"] for r in rows
                           if r["kind"] == "witness" and r["target"] == key)
        return {"state": "HISTORICAL_VIEW", "revision": key, "issuer": claims[key]["issuer"],
                "employer": claims[key]["employer"], "witnesses": witnesses}


def two_stores(f):
    scope = encode([f["source"], f["object"]])
    with TemporaryDirectory() as tmp:
        paths = [Path(tmp) / file for file in ("origin.sqlite", "replica.sqlite")]
        with closing(History(paths[0], scope)) as origin:
            for row in f["events"]:
                origin.receive(row)
            exported = origin.export()
        with closing(History(paths[1], scope)) as replica:
            trace = []
            for row in reversed(exported):
                replica.receive(row)
                trace.append(replica.query(f["cuts"]["friday"], f["valid_day"])["state"])
            replica.receive(exported[0])  # late duplicate
        with closing(History(paths[1], scope)) as replica:
            views = {name: replica.query(cut, f["valid_day"]) for name, cut in f["cuts"].items()}
            arrivals = [r["id"] for r in replica.export()]
            replica.receive(f["renewal"])
            renewed = replica.query(f["renewal"]["pos"], f["valid_day"])
        return {"source_scope": json.loads(scope), "sent": exported, "received": arrivals,
                "friday_trace": trace, "source_views": views, "fresh_attestation": renewed}


def check(editorial, grant, status, use):
    if (use["article"] != editorial["id"] or grant["issuer"] != editorial["source"]
            or use["grant"] != grant["id"]
            or any(use[k] != grant[k] for k in ("holder", "purpose", "work", "revision"))
            or any(use[k] != editorial[k] for k in ("work", "revision"))):
        return "DENY_SCOPE"
    t = stamp(use["at"])
    if not stamp(grant["accepted_at"]) <= t < stamp(grant["expires_at"]):
        return "DENY_WINDOW"
    rule = grant["permissions"].get(use["action"])
    if rule is None:
        return "DENY_ACTION"
    if rule.get("credit") and use.get("credit") != rule["credit"]:
        return "DENY_ATTRIBUTION"
    if (not status or status["issuer"] != grant["issuer"] or status["grant"] != grant["id"]
            or not stamp(status["as_of"]) <= t < stamp(status["fresh_until"])):
        return "INDETERMINATE"
    if status["revoked_at"] is not None and t >= stamp(status["revoked_at"]):
        return "DENY_REVOKED"
    return "ALLOW"


def assess(f, case):
    """One independent scenario. Each allowed request is simulated as performed once."""
    g = {**f["grant"], **f["cases"][case]}
    results = {}
    for u in f["uses"]:
        if u["id"] in results:
            if encode(results[u["id"]]["request"]) != encode(u):
                raise ValueError("changed usage under the same identity")
            continue
        decision = check(f["editorial_record"], g, f["status"], u)
        performed = decision == "ALLOW"
        results[u["id"]] = {"request": u, "decision": decision, "performed": performed,
                             "earned_units": g["permissions"][u["action"]]["fee"] if performed else 0}
    return {"grant_digest": hashlib.sha256(encode(g).encode()).hexdigest(),
            "asset": g["asset"], "uses": dict(sorted(results.items())),
            "total_earned_units": sum(v["earned_units"] for v in results.values())}


def replay():
    data = fixtures()
    rights = data["EC-04"]
    return {"EC-01": two_stores(data["EC-01"]),
            "EC-04": {case: assess(rights, case) for case in rights["cases"]}}


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2, sort_keys=True))
