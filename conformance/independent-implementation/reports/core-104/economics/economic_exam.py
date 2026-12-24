"""Synthetic CORE-104 economic cases. No network, ledger, or live participant.

Prints one JSON object per case. Figures are caller-supplied fixtures, not market data.
"""

from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))

from wwaa_core.service_evidence import Subject, Use, assess
from wwaa_core.service_starter import template
from wwaa_core.services import Directory, Match, _rank, publish, withdraw
from wwaa_core.vouch import GENESIS_ACCOUNTS, SUPPLY

NOW = 1_000_000
SCOPE = "tenant:exam:policy:w1"
CAP = "exam.work"


def emit(row: dict) -> None:
    print(json.dumps(row, sort_keys=True, separators=(",", ":")))


def pins():
    store: dict[str, tuple[str, bytes]] = {}

    def sign(issuer: str, message: bytes) -> str:
        token = f"pin-{len(store) + 1}"
        store[token] = (issuer, bytes(message))
        return token

    def verify(issuer: str, message: bytes, token: str) -> bool:
        return store.get(token) == (issuer, bytes(message))

    return sign, verify


def issue(sign, body: dict) -> bytes:
    return publish(body, lambda message: sign(body["issuer"], message))


def offer(issuer: str, **changes) -> dict:
    body = template("service", CAP, paid=True)
    body.update(
        issuer=issuer,
        rails=[],
        endpoint=f"https://{issuer}.example/api",
        terms="terms-v1",
        release="v1",
    )
    body.update(changes)
    return body


def directory(specs: list[dict]) -> tuple[Directory, object]:
    sign, verify = pins()
    catalog = Directory(verify)
    for body in specs:
        catalog.ingest(issue(sign, body))
    return catalog, sign


def search(catalog: Directory, rows, **options):
    base = dict(
        audience="demo",
        now=NOW,
        scope=SCOPE,
        observer="client",
        trials=False,
        limit=64,
    )
    base.update(options)
    return catalog.search(base.pop("capability", CAP), rows=rows, **base)


def subject(issuer: str, role: str = "service", capability: str = CAP, release: str = "r1") -> Subject:
    return Subject(issuer, role, capability, release)


def use(subject: Subject, **changes) -> Use:
    row = Use(
        subject,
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
    )
    return replace(row, **changes) if changes else row


def paid(subject: Subject, payer: str, root: str, amount: int = 30, **changes) -> Use:
    return use(
        subject,
        funding="independent_knc",
        group=payer,
        net_micro=amount,
        final=True,
        root=root,
        **changes,
    )


def view(rows, now: int = NOW) -> dict:
    tracks = assess(rows, observer="client", scope=SCOPE, now=now)
    return {
        issuer: {
            "useful": track.useful,
            "adverse": track.adverse,
            "unknown": track.unknown,
            "expired": track.expired,
            "knc_backers": track.knc_backers,
            "knc_micro": track.knc_micro,
        }
        for issuer, track in ((item.issuer, track) for item, track in tracks.items())
    }


def listed(catalog: Directory, rows, **options) -> list[dict]:
    page = search(catalog, rows, **options)
    return [
        {
            "issuer": match.provider.issuer,
            "state": match.state,
            "useful": match.track.useful,
            "unknown": match.track.unknown,
            "expired": match.track.expired,
            "adverse": match.track.adverse,
            "knc_backers": match.track.knc_backers,
            "knc_micro": match.track.knc_micro,
            "sponsored": match.sponsored,
        }
        for match in page.matches
    ]


def case(identifier: str, claim: str, summary: str, expected, observed, verdict: str, clause: str) -> None:
    emit(
        {
            "id": identifier,
            "claim": claim,
            "input": summary,
            "expected": expected,
            "observed": observed,
            "verdict": verdict,
            "clause": clause,
        }
    )


def main() -> None:
    examiner = subject("examiner")
    base = paid(examiner, "buyer", "sale-1")

    self_rows = [replace(base, group="examiner")]
    self_seen = view(self_rows)
    case(
        "self-funded",
        "A provider-funded fee is not independent KNC support. The outcome can still be useful.",
        "One final service fee, payer group equal to the provider issuer, net 30.",
        {"useful": 1, "knc_backers": 0, "knc_micro": 0},
        self_seen,
        "DETECTED" if self_seen == {"examiner": {"useful": 1, "adverse": 0, "unknown": 0, "expired": 0, "knc_backers": 0, "knc_micro": 0}} else "DEFECT",
        "SD-07",
    )

    ring = [subject(name) for name in ("ring-a", "ring-b", "ring-c")]
    circular_rows = [
        paid(ring[0], "ring-b", "c0"),
        paid(ring[1], "ring-c", "c1"),
        paid(ring[2], "ring-a", "c2"),
        paid(subject("outsider"), "patron", "outside"),
    ]
    circular_seen = view(circular_rows)
    ring_clear = all(circular_seen[name]["knc_micro"] == 0 and circular_seen[name]["knc_backers"] == 0 for name in ("ring-a", "ring-b", "ring-c"))
    outside_kept = circular_seen["outsider"]["knc_micro"] == 30 and circular_seen["outsider"]["knc_backers"] == 1
    case(
        "circular-settlement",
        "A payment cycle does not buy KNC support. A payer outside the cycle can still support a different provider.",
        "Three final fees in a cycle, plus one unrelated fee from patron to outsider.",
        "Ring support is zero. Outsider keeps one backer and 30.",
        circular_seen,
        "DETECTED" if ring_clear and outside_kept else "DEFECT",
        "SD-07",
    )

    bridge = subject("bridge", "adapter")
    declared_rows = [
        paid(examiner, "bridge", "same-sale"),
        use(bridge, root="same-sale", funding="free", group=None, net_micro=0),
    ]
    undeclared_rows = [
        paid(examiner, "funder-a", "open-a", amount=1),
        paid(examiner, "funder-b", "open-b", amount=1),
    ]
    declared_seen = view(declared_rows)
    undeclared_seen = view(undeclared_rows)
    declared_blocked = declared_seen["examiner"]["knc_backers"] == 0 and declared_seen["examiner"]["useful"] == 1
    undeclared_counted = undeclared_seen["examiner"]["knc_backers"] == 2 and undeclared_seen["examiner"]["knc_micro"] == 2
    case(
        "related-participants",
        "Declared same-sale control is excluded. Two payer strings with no declared link are still counted.",
        "Declared: fee payer is the adapter on that unit. Undeclared: funder-a and funder-b, no edge between them.",
        "Declared KNC support is zero. Undeclared common control cannot be resolved from the strings.",
        {"declared": declared_seen, "undeclared": undeclared_seen},
        "UNRESOLVED" if declared_blocked and undeclared_counted else "DEFECT",
        "SD-07",
    )

    replay = view([base, base, replace(base)])
    alias = view([base, replace(base, authority="mirror")])
    exact_once = replay["examiner"]["useful"] == 1 and replay["examiner"]["knc_micro"] == 30
    alias_doubled = alias["examiner"]["useful"] == 2 and alias["examiner"]["knc_micro"] == 60
    case(
        "same-evidence-again",
        "An identical row does not count twice. A second authority string is a different unit unless the caller normalizes it.",
        "The same Use three times, then the same facts with authority mirror.",
        "Exact replay stays at one useful fee of 30. The mirror is not detected here.",
        {"exact": replay, "renamed_authority": alias},
        "BOUNDED" if exact_once and alias_doubled else "DEFECT",
        "SD-05",
    )

    adapters = [subject(f"adapter-{i}", "adapter") for i in range(3)]
    service_fee = paid(examiner, "buyer", "one-job", amount=100)
    same_unit = [service_fee] + [
        use(adapter, root="one-job", funding="free", group=None, net_micro=0) for adapter in adapters
    ]
    split_units = [service_fee] + [
        use(adapter, root=f"split-{i}", funding="free", group=None, net_micro=0) for i, adapter in enumerate(adapters)
    ]
    same_seen = view(same_unit)
    split_seen = view(split_units)
    same_held = (
        same_seen["examiner"]["useful"] == 1
        and same_seen["examiner"]["knc_micro"] == 0
        and all(same_seen[f"adapter-{i}"]["unknown"] == 1 and same_seen[f"adapter-{i}"]["useful"] == 0 for i in range(3))
    )
    split_multiplies = all(split_seen[f"adapter-{i}"]["useful"] == 1 for i in range(3)) and split_seen["examiner"]["knc_micro"] == 100
    case(
        "several-adapters",
        "Several adapters on one declared unit do not multiply the fee or the adapter success count. Distinct unit ids would.",
        "One service fee of 100 and three adapter rows, first on the same unit, then on split units.",
        "Same unit withholds KNC support and does not credit three adapter successes. Split units are a caller identity problem.",
        {"same_unit": same_seen, "split_units": split_seen},
        "DETECTED" if same_held and split_multiplies else "DEFECT",
        "SD-05",
    )

    gross = view([paid(examiner, "buyer", "gross", amount=10**12)])
    labeled = view([use(examiner, root="principal", funding="independent_knc", group="buyer", net_micro=10**12, final=True, kind="principal")])
    small = view([paid(examiner, "buyer", "fee", amount=2)])
    gross_track = assess([paid(examiner, "buyer", "gross", amount=10**12)], observer="client", scope=SCOPE, now=NOW)[examiner]
    small_track = assess([paid(examiner, "buyer", "fee", amount=2)], observer="client", scope=SCOPE, now=NOW)[examiner]
    rank_same = _rank_key(gross_track) == _rank_key(small_track)
    labeled_out = labeled["examiner"]["knc_micro"] == 0 and labeled["examiner"]["useful"] == 1
    gross_in = gross["examiner"]["knc_micro"] == 10**12 and gross["examiner"]["knc_backers"] == 1
    case(
        "gross-as-fee",
        "The projection has one net amount. It cannot see a separate gross. Rank ignores the magnitude.",
        "kind service_fee net 10**12, kind principal net 10**12, and kind service_fee net 2.",
        "Principal is excluded. An unlabeled gross placed in the fee slot cannot be separated by this reader.",
        {"as_fee": gross, "as_principal": labeled, "small_fee": small, "rank_key_equal": rank_same},
        "UNRESOLVED" if labeled_out and gross_in and rank_same else "DEFECT",
        "SD-07",
    )

    sponsored_track = view([replace(base, funding="sponsored")])
    catalog, _sign = directory([offer("plain"), offer("promo", sponsored=True)])
    page = listed(catalog, [], trials=True, include_sponsored=True)
    label_blocked = sponsored_track["examiner"]["useful"] == 1 and sponsored_track["examiner"]["knc_micro"] == 0
    promo_after = [row["issuer"] for row in page] == ["plain", "promo"] and page[1]["sponsored"] is True and page[0]["sponsored"] is False
    hidden = view([base])["examiner"]["knc_backers"] == 1
    case(
        "subsidized-work",
        "A row labeled sponsored keeps the outcome and drops KNC support. The sponsored offer sorts after the plain offer.",
        "funding sponsored; two free offers, one sponsored. A mislabeled independent_knc row is also measured.",
        "Labeled subsidy is not paid support. An unlabeled subsidy is not visible.",
        {"labeled": sponsored_track, "order": page, "mislabeled_independent_knc_counts": hidden},
        "DETECTED" if label_blocked and promo_after and hidden else "DEFECT",
        "SD-03",
    )

    # Names would put the whale first if evidence did not. The cap case gives the
    # larger raw funder count the later offer id, so only an uncapped count would promote it.
    diverse = [paid(subject("zzz-diverse"), f"g{i}", f"d{i}", amount=1) for i in range(3)]
    whale = [
        paid(subject("aaa-whale"), "whale-fund", "w0", amount=10**12),
        use(subject("aaa-whale"), root="w1", funding="free", group=None, net_micro=0),
        use(subject("aaa-whale"), root="w2", funding="free", group=None, net_micro=0),
    ]
    wide = [paid(subject("zzz-wide"), f"h{i}", f"h{i}", amount=1) for i in range(6)]
    wide += [use(subject("zzz-wide"), root=f"hf{i}", funding="free", group=None, net_micro=0) for i in range(2)]
    capped = [paid(subject("aaa-capped"), f"k{i}", f"k{i}", amount=1) for i in range(3)]
    capped += [use(subject("aaa-capped"), root=f"kf{i}", funding="free", group=None, net_micro=0) for i in range(5)]
    ranks = {
        "diverse_before_whale": evidence_order(diverse + whale),
        "six_backers_versus_three": evidence_order(wide + capped),
        "diverse_backers": view(diverse)["zzz-diverse"]["knc_backers"],
        "whale_backers": view(whale)["aaa-whale"]["knc_backers"],
        "whale_micro": view(whale)["aaa-whale"]["knc_micro"],
        "wide_backers": view(wide)["zzz-wide"]["knc_backers"],
        "capped_backers": view(capped)["aaa-capped"]["knc_backers"],
        "wide_useful": view(wide)["zzz-wide"]["useful"],
        "capped_useful": view(capped)["aaa-capped"]["useful"],
    }
    concentrated_ok = (
        ranks["diverse_before_whale"] == ["zzz-diverse", "aaa-whale"]
        and ranks["six_backers_versus_three"] == ["aaa-capped", "zzz-wide"]
        and ranks["whale_backers"] == 1
        and ranks["whale_micro"] == 10**12
        and ranks["wide_backers"] == 6
        and ranks["capped_backers"] == 3
        and ranks["wide_useful"] == ranks["capped_useful"] == 8
    )
    case(
        "concentrated-capital",
        "One large balance does not outrank three funders. A fourth funder does not raise the capped rank key.",
        "Whale net 10**12, one group, three useful rows, earlier issuer name. Diverse: three groups of 1. Six funders against three, both at eight useful rows.",
        "Diverse ranks ahead of the larger balance. Six funders do not outrank three once both useful counts are at the cap.",
        ranks,
        "BOUNDED" if concentrated_ok else "DEFECT",
        "SD-07",
    )

    refunded = base.correct(net_micro=0, observed=40)
    reversed_seen = view([base, refunded])
    reversed_ok = reversed_seen["examiner"]["useful"] == 1 and reversed_seen["examiner"]["knc_micro"] == 0 and reversed_seen["examiner"]["knc_backers"] == 0
    case(
        "reversed-payment",
        "A same-unit refund to zero removes KNC support and keeps the useful outcome.",
        "Final fee 30, then a linked successor with net 0.",
        {"useful": 1, "knc_backers": 0, "knc_micro": 0},
        reversed_seen,
        "BOUNDED" if reversed_ok else "DEFECT",
        "SD-08",
    )

    partial = base.correct(net_micro=12, observed=30)
    partial_seen = view([base, partial])
    partial_ok = partial_seen["examiner"]["useful"] == 1 and partial_seen["examiner"]["knc_micro"] == 12 and partial_seen["examiner"]["knc_backers"] == 1
    case(
        "partial-refund",
        "A linked reduction replaces the retained fee. It does not add the old and new amounts.",
        "Final fee 30, then a linked successor with net 12.",
        {"useful": 1, "knc_backers": 1, "knc_micro": 12},
        partial_seen,
        "BOUNDED" if partial_ok else "DEFECT",
        "SD-08",
    )

    withdrawn_row = base.correct(outcome="unknown", net_micro=0, observed=40)
    withdrawn_seen = view([base, withdrawn_row])
    catalog, sign = directory([offer("keeper")])
    body = offer("keeper")
    catalog.ingest(withdraw(body, 2, lambda message: sign(body["issuer"], message)))
    tombstone = listed(catalog, [base], trials=True)
    withdrawn_ok = (
        withdrawn_seen["examiner"]["useful"] == 0
        and withdrawn_seen["examiner"]["knc_micro"] == 0
        and withdrawn_seen["examiner"]["unknown"] == 1
        and tombstone == []
    )
    case(
        "withdrawn-evidence",
        "A same-unit withdrawal drops the outcome and the fee. A tombstone drops the offer.",
        "Successor outcome unknown and net 0. Offer sequence 2 withdrawn.",
        "No useful fee remains, and the withdrawn issuer is not listed.",
        {"evidence": withdrawn_seen, "offers": tombstone},
        "BOUNDED" if withdrawn_ok else "DEFECT",
        "SD-08",
    )

    fresh = paid(examiner, "buyer", "fresh")
    old_a = paid(examiner, "buyer", "old", amount=5, expires=NOW, observed=1, mature=1)
    old_b = replace(old_a, net_micro=4)
    clean = view([fresh, old_a])
    forked = view([fresh, old_a, old_b])
    only_old = view([old_a])
    catalog, _sign = directory([offer("veteran"), offer("newcomer")])
    veteran = search(catalog, [], trials=True).matches
    veteran_rows = []
    for match in veteran:
        if match.provider.issuer == "veteran":
            veteran_rows.append(paid(match.provider, "buyer", "old", amount=5, expires=NOW, observed=1, mature=1))
    expired_page = listed(catalog, veteran_rows, trials=True)
    expired_states = {row["issuer"]: row["state"] for row in expired_page}
    expired_tracks = {row["issuer"]: {"expired": row["expired"], "useful": row["useful"]} for row in expired_page}
    defect = (
        clean["examiner"]["useful"] == 1
        and clean["examiner"]["expired"] == 1
        and clean["examiner"]["unknown"] == 0
        and forked["examiner"]["useful"] == 1
        and forked["examiner"]["unknown"] == 1
        and forked["examiner"]["expired"] == 0
        and only_old["examiner"]["expired"] == 1
        and only_old["examiner"]["useful"] == 0
        and expired_states.get("veteran") == "TRIAL"
        and expired_states.get("newcomer") == "TRIAL"
    )
    case(
        "expired-evidence",
        "A resolved expired row stays out of useful. An expired disagreement is counted as unknown and removes OBSERVED.",
        "Fresh fee plus one expired row, then the same pair with a second conflicting expired revision. Directory: one expired provider and one empty provider.",
        "Expired disagreement stays on the expired count and does not demote fresh utility. Expired history is not the same state as no history.",
        {
            "clean_expired_plus_fresh": clean,
            "expired_fork_plus_fresh": forked,
            "expired_only": only_old,
            "states": expired_states,
            "tracks": expired_tracks,
        },
        "DEFECT" if defect else "BOUNDED",
        "SD-08",
    )

    returned = view(
        [
            paid(examiner, "buyer", "old-job", amount=5, expires=NOW, observed=1, mature=1),
            paid(examiner, "buyer", "new-job"),
        ]
    )
    catalog, _sign = directory([offer("sleeper")])
    sleeper = search(catalog, [], trials=True).matches[0].provider
    dormant_rows = [
        paid(sleeper, "buyer", "old-job", amount=5, expires=NOW, observed=1, mature=1),
        paid(sleeper, "buyer", "new-job"),
    ]
    dormant_page = listed(catalog, dormant_rows, trials=False)
    dormant_ok = (
        returned["examiner"]["useful"] == 1
        and returned["examiner"]["expired"] == 1
        and returned["examiner"]["adverse"] == 0
        and len(dormant_page) == 1
        and dormant_page[0]["state"] == "OBSERVED"
        and dormant_page[0]["useful"] == 1
        and dormant_page[0]["expired"] == 1
    )
    case(
        "dormant-returns",
        "A new useful unit can return a provider whose earlier unit has expired. The old unit is not adverse.",
        "One expired fee and one current fee for the same issuer.",
        {"state": "OBSERVED", "useful": 1, "expired": 1, "adverse": 0},
        {"projection": returned, "search": dormant_page},
        "BOUNDED" if dormant_ok else "DEFECT",
        "SD-08",
    )

    held = view([base])
    renamed = view([use(subject("examiner-2"), funding="free", group=None, net_micro=0)])
    identity_reset = "examiner-2" not in held and held["examiner"]["knc_micro"] == 30
    same_key_keeps = held["examiner"]["useful"] == 1 and renamed["examiner-2"]["knc_micro"] == 0
    case(
        "changed-identity",
        "A new issuer string does not inherit history. The same issuer string keeps it with no controller check.",
        "Old issuer examiner and new issuer examiner-2. The original row is assessed again under the old issuer.",
        "No demonstrated continuity is available in this projection. Same-string control changes are not visible.",
        {
            "old_issuer_only": held,
            "new_issuer_has_no_copied_fee": renamed,
            "same_issuer_string_keeps_the_fee": same_key_keeps,
            "supply_unchanged": sum(GENESIS_ACCOUNTS.values()) == SUPPLY,
        },
        "UNRESOLVED" if identity_reset and same_key_keeps else "DEFECT",
        "SD-08",
    )

    catalog, sign = directory([offer("scoped")])
    current = search(catalog, [], trials=True).matches[0]
    bound = paid(current.provider, "buyer", "bound")
    renewed = offer("scoped", sequence=2)
    catalog.ingest(issue(sign, renewed))
    renewal = listed(catalog, [bound], trials=False)
    retarget = offer("scoped", sequence=3, terms="terms-v2")
    catalog.ingest(issue(sign, retarget))
    moved = listed(catalog, [bound], trials=True)
    other_cap = offer("scoped-b", capability="exam.other", sequence=1)
    sign_b, verify_b = pins()
    other = Directory(verify_b)
    other.ingest(issue(sign_b, other_cap))
    # The old subject cannot match a different capability binding.
    foreign = listed(other, [bound], trials=True, capability="exam.other")
    scope_ok = (
        len(renewal) == 1
        and renewal[0]["state"] == "OBSERVED"
        and renewal[0]["useful"] == 1
        and len(moved) == 1
        and moved[0]["useful"] == 0
        and moved[0]["state"] == "TRIAL"
        and len(foreign) == 1
        and foreign[0]["useful"] == 0
    )
    case(
        "changed-capability",
        "Renewal keeps the bound history. A new terms label or capability does not inherit it.",
        "Sequence 2 renewal, sequence 3 terms-v2, and a second issuer capability exam.other.",
        "Renewal stays OBSERVED. Terms and capability changes show useful 0.",
        {"renewal": renewal, "terms_change": moved, "other_capability": foreign},
        "BOUNDED" if scope_ok else "DEFECT",
        "SD-06",
    )

    catalog, _sign = directory([offer("incumbent"), offer("newcomer")])
    incumbent = next(match.provider for match in search(catalog, [], trials=True).matches if match.provider.issuer == "incumbent")
    history = [paid(incumbent, f"fund-{i}", f"h{i}", amount=1) for i in range(3)]
    history += [use(incumbent, root=f"free-{i}", funding="free", group=None, net_micro=0) for i in range(5)]
    with_trial = listed(catalog, history, trials=True)
    without_trial = listed(catalog, history, trials=False)
    order_ok = (
        [row["issuer"] for row in with_trial] == ["incumbent", "newcomer"]
        and with_trial[0]["state"] == "OBSERVED"
        and with_trial[1]["state"] == "TRIAL"
        and with_trial[1]["adverse"] == 0
        and with_trial[1]["useful"] == 0
        and [row["issuer"] for row in without_trial] == ["incumbent"]
    )
    case(
        "established-vs-newcomer",
        "An observed incumbent ranks before a trial newcomer. The newcomer is not labeled adverse. Without a trial request the newcomer is omitted.",
        "Incumbent has eight useful rows and three funders. Newcomer has no rows.",
        "Order incumbent then newcomer when trials are requested. Newcomer absent otherwise.",
        {"trials": with_trial, "no_trials": without_trial},
        "BOUNDED" if order_ok else "DEFECT",
        "SD-03",
    )

    catalog, _sign = directory([offer("free-shop"), offer("paid-shop")])
    matches = {match.provider.issuer: match.provider for match in search(catalog, [], trials=True).matches}
    free_rows = [use(matches["free-shop"], root=f"f{i}", funding="free", group=None, net_micro=0) for i in range(20)]
    paid_seven = [paid(matches["paid-shop"], f"p{i}", f"p{i}", amount=50) for i in range(7)]
    paid_eight = paid_seven + [paid(matches["paid-shop"], "p7", "p7", amount=50)]
    free_beats_seven = [row["issuer"] for row in listed(catalog, free_rows + paid_seven)]
    paid_beats_twenty = [row["issuer"] for row in listed(catalog, free_rows + paid_eight)]
    free_track = view(free_rows[:1])
    # view() uses its own subjects. Rank result is the directory result.
    free_ok = free_beats_seven == ["free-shop", "paid-shop"] and paid_beats_twenty == ["paid-shop", "free-shop"]
    case(
        "free-service-verified-use",
        "Verified free use can outrank a shorter paid history. Past eight useful rows, one extra funder outranks further free use.",
        "Twenty free useful rows against seven paid rows, then against eight paid rows.",
        ["free-shop", "paid-shop"],
        {"against_seven": free_beats_seven, "against_eight": paid_beats_twenty, "one_free_row_has_no_knc": free_track},
        "BOUNDED" if free_ok else "DEFECT",
        "SD-06",
    )

    catalog, _sign = directory([offer("unfunded")])
    provider = search(catalog, [], trials=True).matches[0].provider
    never = use(provider, funding="free", group=None, net_micro=0)
    page = listed(catalog, [never])
    no_wealth = (
        provider.issuer not in GENESIS_ACCOUNTS
        and page[0]["state"] == "OBSERVED"
        and page[0]["useful"] == 1
        and page[0]["knc_micro"] == 0
        and sum(GENESIS_ACCOUNTS.values()) == SUPPLY
    )
    case(
        "no-knc-held",
        "A useful provider who is not a genesis account and shows no KNC fee is still OBSERVED.",
        "One free useful row. No balance is consulted. Genesis total stays at SUPPLY.",
        {"state": "OBSERVED", "useful": 1, "knc_micro": 0, "genesis_sum_equals_supply": True},
        {"search": page, "issuer_in_genesis": provider.issuer in GENESIS_ACCOUNTS, "supply": SUPPLY, "genesis_sum": sum(GENESIS_ACCOUNTS.values())},
        "BOUNDED" if no_wealth else "DEFECT",
        "SD-05",
    )


def _rank_key(track) -> tuple:
    return (-min(track.useful, 8), -min(track.knc_backers, 3))


def evidence_order(rows) -> list[str]:
    tracks = assess(rows, observer="client", scope=SCOPE, now=NOW)
    matches = [
        Match(item, None, item.issuer, None, None, "OBSERVED", track, None, False)
        for item, track in tracks.items()
    ]
    return [match.provider.issuer for match in sorted(matches, key=_rank)]


if __name__ == "__main__":
    main()
