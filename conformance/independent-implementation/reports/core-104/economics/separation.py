"""Pairwise separation checks for the ten CORE-104 economic ideas. Synthetic fixtures."""

from __future__ import annotations

import json
import sys
from dataclasses import fields, replace
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))

from wwaa_core.service_evidence import Subject, Track, Use, assess
from wwaa_core.service_starter import template
from wwaa_core.services import Directory, Match, publish

NOW = 1_000_000
SCOPE = "tenant:sep"
CAP = "exam.work"
NAMES = (
    "advertised capability",
    "demonstrated utility",
    "independently observed execution",
    "verified economic contribution",
    "historical reliability",
    "capital committed to liability",
    "current standing",
    "settlement finality",
    "sponsored activity",
    "unresolved disputes",
)


def emit(row: dict) -> None:
    print(json.dumps(row, sort_keys=True, separators=(",", ":")))


def pins():
    store = {}

    def sign(issuer, message):
        token = f"pin-{len(store) + 1}"
        store[token] = (issuer, bytes(message))
        return token

    def verify(issuer, message, token):
        return store.get(token) == (issuer, bytes(message))

    return sign, verify


def row(**changes) -> Use:
    base = Use(
        Subject("examiner", "service", CAP, "r1"),
        "client",
        SCOPE,
        "ledger",
        "sale",
        "job",
        "KNC-GENESIS",
        10,
        20,
        NOW + 50,
        outcome="useful",
        independent=True,
        funding="independent_knc",
        group="buyer",
        net_micro=30,
        final=True,
    )
    return replace(base, **changes) if changes else base


def track(rows) -> Track:
    found = assess(rows, observer="client", scope=SCOPE, now=NOW)
    return found[Subject("examiner", "service", CAP, "r1")]


def main() -> None:
    plain = track([row()])
    unpaid = track([row(funding="free", group=None, net_micro=0)])
    claimed = track([row(independent=False)])
    principal = track([row(kind="principal")])
    unfinal = track([row(final=False)])
    pay_dispute = track([row(payment_disputed=True)])
    disputed = track([row(disputed=True)])
    expired = track([row(expires=NOW, observed=1, mature=1)])
    old = row(root="old", expires=NOW, observed=1, mature=1)
    fork = track([row(), old, replace(old, net_micro=4)])
    back = row(subject=Subject("buyer", "service", CAP, "r1"), group="examiner", root="back")
    refunded = track([row(), back, back.correct(net_micro=0, observed=40)])
    lapsed = track([row(), replace(back, expires=NOW, observed=1, mature=1)])
    sign, verify = pins()
    catalog = Directory(verify)
    body = template("service", CAP, paid=True)
    body.update(issuer="examiner", rails=[], endpoint="https://examiner.example/api")
    catalog.ingest(publish(body, lambda message: sign("examiner", message)))
    advert = catalog.search(CAP, audience="demo", now=NOW, scope=SCOPE, observer="client", trials=True)
    refused = False
    try:
        catalog.search(
            CAP, audience="demo", now=NOW, scope=SCOPE, observer="client", trials=True, operation_state="DISPUTED"
        )
    except ValueError:
        refused = True
    probes = {
        "advertised_is_not_useful": advert.matches[0].state == "TRIAL" and advert.matches[0].track.useful == 0,
        "independent_flag_required": claimed.useful == 0 and claimed.unknown == 1 and plain.useful == 1,
        "utility_without_fee": unpaid.useful == 1 and unpaid.knc_micro == 0,
        "principal_is_not_fee": principal.useful == 1 and principal.knc_micro == 0,
        "finality_is_not_utility": unfinal.useful == 1 and unfinal.knc_micro == 0 and plain.knc_micro == 30,
        "payment_dispute_keeps_utility": pay_dispute.useful == 1 and pay_dispute.knc_micro == 0,
        "dispute_becomes_unknown": disputed.useful == 0 and disputed.unknown == 1 and not any(item.name == "disputed" for item in fields(Track)),
        "standing_not_granted": refused,
        "expired_not_useful": expired.expired == 1 and expired.useful == 0,
        "expired_disagreement_keeps_fresh_work": fork.useful == 1 and fork.unknown == 0 and fork.expired == 1,
        "finished_reverse_payment_keeps_fee": refunded.knc_micro == lapsed.knc_micro == 30,
        "no_capital_field": "capital" not in Track.__dataclass_fields__ and "capital" not in Match.__dataclass_fields__,
        "no_execution_record": "execution" not in Use.__dataclass_fields__,
    }
    if not all(probes.values()):
        emit({"id": "probes", "ok": False, "probes": probes})
        raise SystemExit(1)
    # text: different clauses. sdk: apart, partial, or collapsed, from the probes.
    note = {
        frozenset(("demonstrated utility", "independently observed execution")): (
            "apart",
            "partial",
            "SD-06 asks both questions. The SDK uses outcome and a caller boolean on one row, with no execution record.",
        ),
        frozenset(("demonstrated utility", "historical reliability")): (
            "apart",
            "apart",
            "Expired rows stay off useful, also when they disagree. Fresh work keeps its state.",
        ),
        frozenset(("demonstrated utility", "unresolved disputes")): (
            "apart",
            "partial",
            "A disputed row does not count as useful, but Track records it as unknown.",
        ),
        frozenset(("independently observed execution", "historical reliability")): (
            "apart",
            "apart",
            "The caller flag is separate. An expired disagreement does not touch a fresh independent result.",
        ),
        frozenset(("independently observed execution", "unresolved disputes")): (
            "apart",
            "partial",
            "independent true does not outvote disputed. Both unresolved states share unknown.",
        ),
        frozenset(("verified economic contribution", "historical reliability")): (
            "apart",
            "apart",
            "An expired or refunded payment in the other direction leaves a live fee alone.",
        ),
        frozenset(("verified economic contribution", "capital committed to liability")): (
            "apart",
            "partial",
            "kind principal is excluded. The SDK has no liability field, so a bond labeled service_fee is not distinguishable.",
        ),
        frozenset(("verified economic contribution", "sponsored activity")): (
            "apart",
            "partial",
            "funding sponsored drops the fee. The same fee labeled independent_knc is counted.",
        ),
        frozenset(("verified economic contribution", "unresolved disputes")): (
            "apart",
            "apart",
            "payment_disputed removes the fee and leaves the useful outcome.",
        ),
        frozenset(("historical reliability", "unresolved disputes")): (
            "apart",
            "partial",
            "A live dispute and a history without one clear latest row both increment unknown.",
        ),
    }
    default = (
        "apart",
        "apart",
        "The two measures move separately in the fixtures, or one of them is not an output of this SDK.",
    )
    for i, left in enumerate(NAMES):
        for right in NAMES[i + 1 :]:
            text, sdk, why = note.get(frozenset((left, right)), default)
            emit({"pair": [left, right], "text": text, "sdk": sdk, "why": why, "probes_ok": True})


if __name__ == "__main__":
    main()
