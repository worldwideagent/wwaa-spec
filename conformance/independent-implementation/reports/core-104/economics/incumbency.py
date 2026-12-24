"""Synthetic incumbency simulation. A made-up market, not a forecast or a deployment.

Observers use the SDK ranker (useful cap 8, funder cap 3). Trial candidates are
included only when the draw requests them. One policy takes the first listed row.
The other, on a trial draw, takes the best row whose state is TRIAL.
"""

from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))

from wwaa_core.service_evidence import Subject, Track, Use, assess
from wwaa_core.service_starter import template
from wwaa_core.services import Directory, Match, _rank, publish

NOW = 1_000_000
SCOPE = "synthetic:incumbency"
CAP = "exam.work"
HORIZON = 30
ARRIVE_NEW = 10
ARRIVE_LATE = 20
SEEDS = range(30)
OBSERVERS = (1, 8, 16)
TRIALS = (0.0, 0.02, 0.05, 0.10)


def pins():
    store = {}

    def sign(issuer, message):
        token = f"pin-{len(store) + 1}"
        store[token] = (issuer, bytes(message))
        return token

    def verify(issuer, message, token):
        return store.get(token) == (issuer, bytes(message))

    return sign, verify


def offer(issuer: str) -> dict:
    body = template("service", CAP, paid=True)
    body.update(issuer=issuer, rails=[], endpoint=f"https://{issuer}.example/api")
    return body


def median(values: list[float]):
    if not values:
        return None
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def band(values: list[float]) -> dict:
    if not values:
        return {"min": None, "median": None, "max": None, "n": 0}
    return {
        "min": round(min(values), 4),
        "median": round(median(values), 4),
        "max": round(max(values), 4),
        "n": len(values),
    }


def build_market(seed: int):
    rng = random.Random(seed)
    sign, verify = pins()
    catalog = Directory(verify)
    providers = []
    qualities = [round(rng.uniform(0.45, 0.75), 4) for _ in range(3)]
    qualities.append(round(min(0.97, max(qualities) + 0.18), 4))
    qualities.append(round(rng.uniform(0.35, 0.80), 4))
    arrivals = [0, 0, 0, ARRIVE_NEW, ARRIVE_LATE]
    backers = [rng.randrange(0, 4) for _ in range(3)] + [0, 0]
    for index, quality in enumerate(qualities):
        issuer = f"s{seed}p{index}"
        body = offer(issuer)
        catalog.ingest(publish(body, lambda message, issuer=issuer: sign(issuer, message)))
        providers.append(
            {
                "issuer": issuer,
                "quality": quality,
                "arrival": arrivals[index],
                "backers": backers[index],
                "cohort": "first-three" if index < 3 else ("newcomer" if index == 3 else "later"),
            }
        )
    found = {
        match.provider.issuer: match.provider
        for match in catalog.search(
            CAP, audience="demo", now=NOW, scope=SCOPE, observer="setup", trials=True
        ).matches
    }
    for provider in providers:
        provider["subject"] = found[provider["issuer"]]
    return providers


def initial_rows(provider, observer: str, seed: int) -> list[Use]:
    rows = []
    for index in range(3):
        paid = index < provider["backers"]
        rows.append(
            Use(
                provider["subject"],
                observer,
                SCOPE,
                "ledger",
                f"init-{seed}-{provider['issuer']}-{index}",
                "job",
                "KNC-GENESIS",
                1,
                1,
                NOW + 10,
                outcome="useful",
                independent=True,
                funding="independent_knc" if paid else "free",
                group=f"fund-{seed}-{index}" if paid else None,
                net_micro=1 if paid else 0,
                final=paid,
            )
        )
    return rows


def choose(providers, rows, observer: str, period: int, trial: bool, tracks):
    matches = []
    for provider in providers:
        if provider["arrival"] > period:
            continue
        track = tracks.get(provider["subject"], Track())
        if track.adverse:
            raise RuntimeError("adverse row was not part of this fixture")
        observed = bool(track.useful) and not track.unknown
        if observed or trial:
            matches.append(
                Match(
                    provider["subject"],
                    None,
                    provider["issuer"],
                    None,
                    None,
                    "OBSERVED" if observed else "TRIAL",
                    track,
                    None,
                    False,
                )
            )
    matches.sort(key=_rank)
    return matches


def run(seed: int, providers, observers: int, trial_p: float, shared: bool, policy: str):
    rng = random.Random(seed + 100_003 * observers + int(trial_p * 1000) * 17 + (1 if shared else 0) + (0 if policy == "top" else 9_000_001))
    pools = {"shared": []} if shared else {f"o{i}": [] for i in range(observers)}
    targets = ["shared"] * observers if shared else [f"o{i}" for i in range(observers)]
    for provider in providers:
        if provider["cohort"] != "first-three":
            continue
        for name in pools:
            pools[name].extend(initial_rows(provider, name, seed))
    counts = {name: {provider["issuer"]: 3 if provider["cohort"] == "first-three" else 0 for provider in providers} for name in pools}
    track_cache = {}

    def tracks_for(name):
        key = (name, len(pools[name]))
        cached = track_cache.get(key)
        if cached is None:
            cached = assess(pools[name], observer=name, scope=SCOPE, now=NOW)
            track_cache[key] = cached
        return cached
    filled = incumbent = 0
    filled_after = incumbent_after = 0
    gap_sum = 0.0
    gap_n = 0
    newcomer_at = None
    newcomer_main = None
    issuer_of = {provider["subject"].issuer: provider for provider in providers}
    for period in range(HORIZON):
        present = [provider["quality"] for provider in providers if provider["arrival"] <= period]
        best = max(present) if present else 0.0
        for name in targets:
            trial_draw = rng.random() < trial_p
            if policy == "top":
                matches = choose(providers, pools[name], name, period, trial_draw, tracks_for(name))
                picked = matches[0] if matches else None
                main_slot = True
            elif trial_draw:
                matches = choose(providers, pools[name], name, period, True, tracks_for(name))
                trials = [match for match in matches if match.state == "TRIAL"]
                picked = trials[0] if trials else (matches[0] if matches else None)
                main_slot = not trials
            else:
                matches = choose(providers, pools[name], name, period, False, tracks_for(name))
                picked = matches[0] if matches else None
                main_slot = True
            if picked is None:
                continue
            provider = issuer_of[picked.provider.issuer]
            filled += 1
            if provider["cohort"] == "first-three":
                incumbent += 1
            if period >= ARRIVE_NEW:
                filled_after += 1
                gap_sum += best - provider["quality"]
                gap_n += 1
                if provider["cohort"] == "first-three":
                    incumbent_after += 1
            if provider["cohort"] == "newcomer":
                if newcomer_at is None:
                    newcomer_at = period - ARRIVE_NEW
                if main_slot and newcomer_main is None:
                    newcomer_main = period - ARRIVE_NEW
            if rng.random() < provider["quality"] and counts[name][provider["issuer"]] < 9:
                pools[name].append(
                    Use(
                        provider["subject"],
                        name,
                        SCOPE,
                        "ledger",
                        f"job-{period}-{name}-{provider['issuer']}-{counts[name][provider['issuer']]}",
                        "job",
                        "KNC-GENESIS",
                        1,
                        1,
                        NOW + 10,
                        outcome="useful",
                        independent=True,
                    )
                )
                counts[name][provider["issuer"]] += 1
    return {
        "share": incumbent / filled if filled else None,
        "share_after": incumbent_after / filled_after if filled_after else None,
        "gap": gap_sum / gap_n if gap_n else None,
        "delay": newcomer_at,
        "main_delay": newcomer_main,
    }


def summarize(rows: list[dict]) -> dict:
    return {
        "incumbent_share": band([row["share"] for row in rows if row["share"] is not None]),
        "incumbent_share_after_arrival": band([row["share_after"] for row in rows if row["share_after"] is not None]),
        "quality_gap_after_arrival": band([row["gap"] for row in rows if row["gap"] is not None]),
        "periods_until_newcomer_works": band([row["delay"] for row in rows if row["delay"] is not None]),
        "newcomer_never_works": sum(row["delay"] is None for row in rows),
        "periods_until_newcomer_wins_main_slot": band([row["main_delay"] for row in rows if row["main_delay"] is not None]),
        "newcomer_never_wins_main_slot": sum(row["main_delay"] is None for row in rows),
    }


def adverse_is_excluded() -> bool:
    subject = Subject("probe", "service", "exam.work", "r1")
    good = Use(subject, "shared", SCOPE, "ledger", "g", "job", "KNC-GENESIS", 1, 1, NOW + 10, outcome="useful", independent=True)
    bad = Use(subject, "shared", SCOPE, "ledger", "b", "job", "KNC-GENESIS", 1, 1, NOW + 10, outcome="adverse", independent=True)
    tracks = assess([good, bad], observer="shared", scope=SCOPE, now=NOW)
    return tracks[subject].adverse == 1 and tracks[subject].useful == 1


def main() -> None:
    started = time.monotonic()
    markets = {seed: build_market(seed) for seed in SEEDS}
    results = {}
    for policy in ("top", "customer_trial"):
        for shared in (False, True):
            for observers in OBSERVERS:
                for trial_p in TRIALS:
                    key = f"{policy}|{'shared' if shared else 'private'}|observers={observers}|trial={trial_p}"
                    results[key] = summarize(
                        [run(seed, markets[seed], observers, trial_p, shared, policy) for seed in SEEDS]
                    )
    print(
        json.dumps(
            {
                "synthetic_market": True,
                "not_a_forecast": True,
                "seeds": 30,
                "horizon": HORIZON,
                "newcomer_arrives": ARRIVE_NEW,
                "ranking": "services._rank caps useful at 8 and knc_backers at 3",
                "policies": {
                    "top": "With probability trial, include TRIAL rows, then take the first ranked row.",
                    "customer_trial": "With probability trial, take the best TRIAL row. Otherwise take the best OBSERVED row.",
                },
                "quality": "A filled job appends one useful row with probability equal to latent quality. No adverse row is written.",
                "adverse_would_exclude": adverse_is_excluded(),
                "seconds": round(time.monotonic() - started, 3),
                "results": results,
            },
            sort_keys=True,
            separators=(",", ":"),
        )
    )


if __name__ == "__main__":
    main()
