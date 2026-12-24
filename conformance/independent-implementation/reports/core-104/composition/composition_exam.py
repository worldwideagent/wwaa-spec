#!/usr/bin/env python3
"""Fifteen composition probes with synthetic records. Usage: composition_exam.py PATH_OF_THE_SDK

Each line names a row of CORE-104-COMPOSITION-MATRIX.md. The exit code is 1 when a probe fails.
"""

from contextlib import closing
from copy import deepcopy
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory

SDK = Path(sys.argv[1]).resolve()
SPEC = Path(__file__).resolve().parents[5]
sys.path[:0] = [str(SDK), str(SDK / "tests"), str(SPEC / "composition")]
FAILED = []

from commerce_schedule import World
from reliance import Observation, assess as assess_reliance, display
from test_commerce import Rig
from test_reliance_withdrawal import exercise as withdrawal_history
from uncertainty import EXAMPLE, Handoff, contract, handoff
import test_standing as standing
from wwaa_core.commerce import Refused
from wwaa_core.service_evidence import Subject, Use, assess
from wwaa_core.service_starter import template
from wwaa_core.services import Directory, publish

ARGS = dict(audience="demo", now=10, scope="synthetic", observer="local")


def emit(identifier, expected, observed):
    if observed != expected:
        FAILED.append(identifier)
    print(json.dumps({
        "id": identifier,
        "expected": expected,
        "observed": observed,
        "verdict": "PASS" if observed == expected else "FAIL",
    }, sort_keys=True, separators=(",", ":")))


def refused(call):
    try:
        call()
    except Refused:
        return "REFUSED"
    return "ACCEPTED"


def directory():
    def sign(issuer, message):
        return issuer + ":" + hashlib.sha256(message).hexdigest()

    def verify(issuer, message, signature):
        return signature == sign(issuer, message)

    return Directory(verify), sign


def capability_change():
    d, sign = directory()
    body = template("service", "temporal-standing.examine") | {"rails": []}
    raw = publish(body, lambda message: sign(body["issuer"], message))
    d.ingest(raw)
    original = d.find(body["capability"], trials=True, **ARGS)[0]
    evidence = Use(original.provider, "local", "synthetic", "owner", "op", "unit", "free",
                   1, 1, 100, outcome="useful", independent=True)
    changed = body | {"effect": "execute", "sequence": 2}
    d.ingest(publish(changed, lambda message: sign(changed["issuer"], message)))
    try:
        d.offer(original.offer_id, audience="demo", now=10)
        old_offer = "AVAILABLE"
    except ValueError:
        old_offer = "SUPERSEDED"
    current = d.find(body["capability"], effect="execute", trials=True, rows=[evidence], **ARGS)
    inherited = d.find(body["capability"], effect="execute", rows=[evidence], **ARGS)
    expected = {"old_offer": "SUPERSEDED", "new_state": "TRIAL", "history_carried": False}
    observed = {"old_offer": old_offer, "new_state": current[0].state,
                "history_carried": bool(inherited)}
    emit("CM-01", expected, observed)


def standing_change():
    rows = standing.exercise(["TRY", "CLOSE", "TRY"])
    observed = {"standing": [row[0] for row in rows], "actions": [row[1] for row in rows],
                "bookings": rows[-1][2], "instructions": rows[-1][3]}
    expected = {"standing": ["PRESERVED", None], "actions": ["COMMIT", "RECOVER"],
                "bookings": 1, "instructions": 1}
    emit("CM-02", expected, observed)


def receipt_conflict(path):
    r = Rig(path)
    r.start()
    r.all(r.close())
    r.replace()
    contrary = r.signed_receipt(2, "EFFECT_FINAL", 1)
    observed = {"contrary_receipt": r.b.receive("A", contrary),
                "successor_dispatch": refused(lambda: r.broker().execute("B", r.auth, 8))}
    expected = {"contrary_receipt": "REVIEW", "successor_dispatch": "REFUSED"}
    emit("CM-03", expected, observed)


def payment_without_execution(path):
    w = World(path)
    capture, _ = w.wait_payment()
    charge = w.send(2, capture)
    observed = {"payment": charge["receipt"]["disposition"],
                "order": w.owner(0).status(w.p, 6)["receipt"]["disposition"],
                "inventory": w.owner(1).status(w.p, 6)["receipt"]["disposition"],
                "replacement": w.attempt("B", 7), "remaining": w.b.remaining}
    expected = {"payment": "EFFECT_FINAL", "order": "FENCED_UNUSED",
                "inventory": "FENCED_UNUSED", "replacement": "REFUSED", "remaining": 92}
    emit("CM-04", expected, observed)


def execution_payment_unknown(path):
    r = Rig(path)
    command = r.start()
    r.send(0, command)
    r.send(1, command)
    payment = r.owner(2).status(r.p, 5)["receipt"]["disposition"]
    subject = Subject("examiner", "service", "review", "r1")
    row = Use(subject, "client", "scope", "owner", "op", "unit", "free",
              1, 100, 200, outcome="useful", independent=True)
    track = assess([row], observer="client", scope="scope", now=10)[subject]
    utility = "useful" if track.useful == 1 else "unknown" if track.unknown == 1 else "other"
    observed = {"execution": "EFFECT_FINAL", "payment": payment,
                "replacement": refused(lambda: r.replace()), "utility_before_maturity": utility}
    expected = {"execution": "EFFECT_FINAL", "payment": "PENDING",
                "replacement": "REFUSED", "utility_before_maturity": "useful"}
    emit("CM-05", expected, observed)


def lost_acknowledgement(path):
    w = World(path)
    command = w.start()

    def lose_reply(_):
        raise RuntimeError("synthetic lost acknowledgement")

    try:
        w.owner(1, signer=lose_reply).process(w.p, command, 4)
    except RuntimeError:
        pass
    recovered = w.owner(1).process(w.p, command, 5)
    with closing(sqlite3.connect(path / "INVENTORY.db")) as db:
        effects = db.execute("SELECT count(*) FROM business").fetchone()[0]
    observed = {"disposition": recovered["receipt"]["disposition"], "effects": effects,
                "broker_remaining": w.b.remaining}
    expected = {"disposition": "EFFECT_FINAL", "effects": 1, "broker_remaining": 92}
    emit("CM-06", expected, observed)


def attribution_withdrawal():
    final = list(withdrawal_history(
        ("withdraw", "grant", "publish", "receipt", "settle", "receipt")))[-1]
    observed = {"history": list(final[0]), "releases": list(final[1]),
                "accruals": list(final[2]), "reserve": final[3], "paid": final[4]}
    expected = {"history": ["accepted", "withdrawn"], "releases": [],
                "accruals": ["use-1"], "reserve": 0, "paid": 7}
    emit("CM-07", expected, observed)


def ownership_or_scope_change():
    plan = contract(EXAMPLE.read_text())
    source = plan["choice"]["primary"]
    transfer = Handoff(uncertainty_scope(plan), source, plan["choice"]["standby"][0], 4,
                       True, True, True, True, True, True)
    eligible = handoff(plan, transfer, source, 4, unforeseen=False)
    blocked = handoff(plan, replace(transfer, open_effects_resolved=False),
                      source, 4, unforeseen=False)
    observed = {"complete_handoff": eligible, "open_effect": blocked}
    expected = {"complete_handoff": "ELIGIBLE_FOR_OWNER_CAS", "open_effect": "OBSERVE_ONLY"}
    emit("CM-09", expected, observed)


def uncertainty_scope(plan):
    return (plan["operation"], plan["terms"], plan["scope"], plan["effect"],
            json.dumps(plan, sort_keys=True, separators=(",", ":"), allow_nan=False))


def competing_agents(path):
    w = World(path)
    w.start()
    w.all(w.close())
    result = w.contend(7)
    observed = {"results": sorted(result.values()), "remaining": w.b.remaining}
    expected = {"results": ["REFUSED", "RESERVED"], "remaining": 93}
    emit("CM-10", expected, observed)


def conflicting_histories():
    facts = [Observation("inn", True), Observation("monitor", True),
             Observation("calendar", True), Observation("calendar", False)]
    assessment = assess_reliance(facts)
    observed = {"assessment": assessment.conclusion,
                "display": display(assessment, "independent", "PRESERVED").text,
                "exposure": display(assessment, "independent", "PRESERVED").exposure}
    expected = {"assessment": "CONFLICT", "display": "refer discrepancy",
                "exposure": "retain eight units pending payment owner"}
    emit("CM-11", expected, observed)


def payment_reversal(path):
    w = World(path)
    capture, _ = w.wait_payment()
    w.send(2, capture)
    remedy = w.close(refund=8)
    refund = w.send(2, remedy)
    replay = w.send(2, remedy)
    observed = {"disposition": refund["receipt"]["disposition"], "payments": w.payments(),
                "replay_identical": replay == refund, "remaining": w.b.remaining}
    expected = {"disposition": "EFFECT_REVERSED",
                "payments": [["A", "EXECUTE", 8], ["A", "REVERSE", -8]],
                "replay_identical": True, "remaining": 100}
    observed["payments"] = [list(row) for row in observed["payments"]]
    emit("CM-13", expected, observed)


def several_adapters():
    subjects = [Subject(name, "adapter", "translate", "r1")
                for name in ("adapter-a", "adapter-b", "adapter-c")]
    rows = [Use(subject, "client", "scope", "owner", "op", "unit", "KNC-GENESIS",
                1, 1, 100, outcome="useful", independent=True, funding="independent_knc",
                group="funder-" + str(index), net_micro=10, final=True)
            for index, subject in enumerate(subjects)]
    tracks = assess(rows, observer="client", scope="scope", now=10)
    observed = {"useful": sum(tracks[s].useful for s in subjects),
                "unknown": sum(tracks[s].unknown for s in subjects),
                "paid_support": [tracks[s].knc_micro for s in subjects]}
    expected = {"useful": 0, "unknown": 3, "paid_support": [0, 0, 0]}
    emit("CM-15", expected, observed)


def refuse_everything():
    broken = deepcopy(standing.EXPECTED)
    broken["TS-T01"][0] = ["UNRESOLVED", "HOLD", 0, 0, 0]
    try:
        standing.compare(broken)
        detected = False
    except ValueError as error:
        detected = str(error).startswith("TS-T01")
    observed = {"blanket_refusal_detected": detected,
                "positive_control": standing.EXPECTED["TS-T01"][0]}
    expected = {"blanket_refusal_detected": True,
                "positive_control": ["PRESERVED", "COMMIT", 1, 1, 0]}
    emit("CM-16", expected, observed)


def correlated_evidence():
    base = [Observation("inn", True), Observation("monitor", True), Observation("calendar", True)]
    repeated = assess_reliance(base * 3)
    correlated = assess_reliance([Observation("inn", True), Observation("monitor", True),
                                  Observation("managed-calendar", True)])
    observed = {"independent": assess_reliance(base).conclusion,
                "repeated": repeated.conclusion, "correlated": correlated.conclusion,
                "correlated_limits": list(correlated.limits)}
    expected = {"independent": "YES", "repeated": "YES", "correlated": "GAP",
                "correlated_limits": ["shared control"]}
    emit("CM-17", expected, observed)


def unresolved_restart(path):
    r = Rig(path)
    r.start()
    before = r.b.status("A", 4)
    reopened = r.broker()
    observed = {"before": before["status"], "after": reopened.status("A", 5)["status"],
                "remaining": reopened.remaining,
                "replacement_before": refused(lambda: r.replace()),
                "replacement_after": refused(lambda: r.replace(reopened))}
    expected = {"before": "UNKNOWN", "after": "UNKNOWN", "remaining": 2,
                "replacement_before": "REFUSED", "replacement_after": "REFUSED"}
    emit("CM-20", expected, observed)


def main():
    capability_change()
    standing_change()
    with TemporaryDirectory(prefix="composition-") as temporary:
        root = Path(temporary)
        for name, function in (
            ("receipt", receipt_conflict),
            ("paid-no-work", payment_without_execution),
            ("work-no-payment", execution_payment_unknown),
            ("lost-ack", lost_acknowledgement),
            ("competition", competing_agents),
            ("reversal", payment_reversal),
            ("restart", unresolved_restart),
        ):
            path = root / name
            path.mkdir()
            function(path)
    attribution_withdrawal()
    ownership_or_scope_change()
    conflicting_histories()
    several_adapters()
    refuse_everything()
    correlated_evidence()


if __name__ == "__main__":
    main()
    sys.exit(bool(FAILED))
