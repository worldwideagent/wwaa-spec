"""Keep the optional v5.6.2 observer separate from the baseline and the wire."""

import csv
import hashlib
import json
import sys
from pathlib import Path

import product_checks
from inventory import PUBLISHED

RESEARCH = Path(__file__).resolve().parents[1] / "docs/v5.6.2/research"
# One explicit oracle for every acceptance family, plus both crash boundaries,
# adjustment, journal conflict and worker recovery controls. This list does not
# select a subset of the test files. The runner executes the whole files.
CASES = {
    "liquidity_book": [
        "liq_t01_cold_start",
        "liq_t05_offline_bond_lien_is_one_slice",
        "liq_t06_unresolved_beyond_funded_horizon",
        "liq_t07_fixed_arithmetic_and_clock",
        "liq_t08_competing_writers_and_crash_recovery",
    ],
    "liquidity_sales": [
        "LIQ_T02_same_activity",
        "LIQ_T03_subsidy_lineage",
        "LIQ_T04_reversal_and_late_correction",
        "LIQ_T11_incentive_stress",
        "correction_cannot_flip_payment_or_erase_a_refund",
        "zero_fee_use_is_distinct_from_positive_fees_below_the_floor",
    ],
    "liquidity_observer": [
        "LIQ_T09_conflicting_price_and_controls",
        "LIQ_T10_market_shocks",
        "LIQ_T12_checkpoint_missing_owner_and_replay",
        "conflicting_readers_preserve_both_and_pause",
        "diagnostic_grid_and_inclusive_endpoints",
        "offline_cli_uses_only_supplied_files",
    ],
    "economic_composition": [
        "LIQ_T06_dispute_beyond_horizon_preserves_backing_and_endowment",
        "LIQ_T08_competing_writers_lost_reply_and_restart[before]",
        "LIQ_T08_competing_writers_lost_reply_and_restart[after]",
    ],
    "protocol_invariants": [
        "worker_checkpoint_carry_cannot_back_another_operation[reserved]",
        "worker_checkpoint_carry_cannot_back_another_operation[unknown]",
        "worker_legacy_unlinked_hold_requires_recovery_before_cutover",
        "worker_legacy_shortfall_keeps_confirmed_capture",
    ],
}
REQUIRED = [f"tests/test_{file}.py::test_{case}" for file, cases in CASES.items() for case in cases]

# A reference is a local exercise of part of a proposal, never a qualification.
# Controls requiring empirical, external or monetary powers remain out of scope.
EXERCISES = {
    1: [1], 2: [4, 6, 12], 3: [5], 4: [9], 5: [1, 9],
    9: [9, 10], 11: [6, 7], 12: [4], 13: [3], 14: [4, 11],
    15: [3, 11], 16: [11], 17: [2, 3, 4], 18: [7], 19: [7],
    21: [6, 11], 22: [1, 12], 23: [5, 12], 25: [12],
}
EXCLUSIONS = {
    6: "Paired field scenarios and risk evidence are absent.",
    7: "No benefit, margin or availability estimates for a live population.",
    8: "No tracing of actual appropriations and subsequent use.",
    10: "No replacement issuer or retirement store.",
    20: "Local VOUCH writer race only. No experimental asset posting or issuance.",
    24: "No empirical pilot, preregistration or holdout.",
}


def test_families():
    tests = {}
    for case in range(1, 13):
        name = f"LIQ-T{case:02d}"
        marker = f"::test_liq_t{case:02d}_"
        tests[name] = [node for node in REQUIRED if marker in node.lower()]
        if not tests[name]:
            raise ValueError(f"missing observation test for {name}")
    return tests


def inventory(revision):
    with (RESEARCH / "requirements.csv").open(encoding="utf-8", newline="") as source:
        rules = list(csv.DictReader(source))
    expected = [f"LIQ-{i:03d}" for i in range(1, 26)]
    if [row["rule"] for row in rules] != expected:
        raise ValueError("changed liquidity review inventory")
    limits = {4: "Sensitivity to assumed turnover only. No calibration from live data.", **EXCLUSIONS}
    return {
        "profile": "VOUCH-LIQUIDITY/0.1",
        "edition": "v5.6.2 review",
        "sdk": revision,
        "scope": "Private offline fixtures on prevalidated source material. No profile certification.",
        "production_qualified": False,
        "posting_authority": False,
        "tests": test_families(),
        "rules": {
            row["rule"]: {
                "folio": row["folio"],
                "related_local_exercises": [f"LIQ-T{x:02d}" for x in EXERCISES.get(i, [])],
                "scope": limits.get(i, "partial offline example"),
            }
            for i, row in enumerate(rules, 1)
        },
    }


FILES = (
    "tests/test_liquidity_book.py", "tests/test_liquidity_sales.py", "tests/test_liquidity_observer.py",
    "wwaa_client/cli.py", "wwaa_client/observatory.py", "wwaa_client/observation_journal.py",
    "wwaa_core/liquidity.py", "wwaa_core/liquidity_book.py", "wwaa_core/liquidity_sales.py", "wwaa_core/vouch.py",
)


EDITION = (
    f"https://github.com/worldwideagent/wwaa-spec/blob/{PUBLISHED}/"
    "docs/v5.6.2/WWAA-KNC-economics.md#page-745c"
)


def check_report(report, expected):
    if not (
        report.get("profile") == "VOUCH-LIQUIDITY/0.1"
        and report.get("sdk") == "5.6.2"
        and report.get("edition") == EDITION
        and report.get("command") == "python -m pytest -q tests/test_liquidity*.py -k liq_t"
        and report.get("mode") == "OBSERVE"
        and report.get("posting_authority") is False
        and report.get("results") == {"tests": 12, "failures": 0, "errors": 0, "skipped": 0}
        and all(type(value) is int for value in report["results"].values())
        and report.get("sha256") == expected
    ):
        raise ValueError("stale or invalid SDK observation evidence")
    families = test_families()
    expected_rows = []
    for case, nodes in families.items():
        selected = [node for node in nodes if node.startswith("tests/test_liquidity")]
        if len(selected) != 1:
            raise ValueError(f"ambiguous observation oracle for {case}")
        expected_rows.append({"case": case, "test": selected[0], "result": "passed"})
    if report.get("scenarios") != expected_rows:
        raise ValueError("missing or misattributed observation result")


def check_evidence(sdk):
    report = json.loads((sdk / "evidence/liquidity-v5.6.2.json").read_text())
    expected = {file: hashlib.sha256((sdk / file).read_bytes()).hexdigest() for file in FILES}
    check_report(report, expected)


def verify(sdk):
    product_checks.execute(
        sdk,
        product_checks.test_env(),
        [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-vv",
         "--color=no", *(f"tests/test_{key}.py" for key in CASES)],
        REQUIRED,
    )
