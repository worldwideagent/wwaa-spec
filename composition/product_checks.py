"""Required product observations for the 13 locally implemented subsets.

Run on exact clean revisions through check.py. The registry cannot select
commands. An independently specified node ID must PASS, even in a green job.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

CROSS = "tests/test_cross_authority.py"
ECONOMIC = "tests/test_economic_composition.py"
PEER = "tests/protocol/node/test_r2_memory_border_owner_housekeeping.py"
PEER_CASE = "test_peer_admission_requires_current_scope"
PEER_REQUIRED = [
    f"{PEER}::{PEER_CASE}[{param}]"
    for param in (
        "domain-ReasonCode.EVIDENCE_SIGNATURE_INVALID",
        "writer-ReasonCode.WRITER_FENCED",
        "missing-writer-ReasonCode.WRITER_FENCED",
        "channel-ReasonCode.GRANT_RESTRICTED",
    )
]
SDK = {
    "ROUTE": (CROSS, ["test_cmp_route_001_endpoint_change_requires_a_fresh_scoped_grant"]),
    "COMPUTE": (CROSS, ["test_cmp_compute_001_reassigned_unit_requires_own_commitment_and_payout"]),
    "EXIT": (CROSS, ["test_cmp_exit_001_public_export_preserves_only_the_authorized_view"]),
    "CLIENT": (CROSS, ["test_cmp_client_001_resolve_offline_use_before_transfer"]),
    "IDENTITY": (CROSS, ["test_cmp_identity_001_rotation_keeps_history_separate_from_authority"]),
    "MIGRATION": (CROSS, ["test_cmp_migration_001_reconcile_new_obligations_and_pin_old_terms"]),
    "CLEAR": (
        ECONOMIC,
        [
            "test_CLEAR_prepared_exclusion_dispute_and_restart",
            "test_CLEAR_maturity_consent_rollback_and_abort",
            "test_CLEAR_two_operators_cannot_prepare_same_source",
            "test_CLEAR_statement_failure_does_not_orphan_shares_inside_a_larger_transaction",
        ],
    ),
    "HOLD": (
        ECONOMIC,
        [
            "test_HOLD_backing_is_exclusive_and_lost_cover_stops_outbox[lien]",
            "test_HOLD_backing_is_exclusive_and_lost_cover_stops_outbox[horizon]",
            "test_HOLD_funded_execution_and_exact_d183_return",
            "test_HOLD_tariff_after_decay_preserves_integer_residue_and_replay",
        ],
    ),
    "TRUST": (
        ECONOMIC,
        [
            "test_TRUST_scope_aliases_and_durable_evidence_replay",
            "test_TRUST_excludes_cycles_subsidy_and_pending_labels",
            "test_TRUST_sponsored_return_link_does_not_hide_a_cycle",
        ],
    ),
}
# One handoff checks both the royalty allocation and a policy change while
# settlement is pending. Do not count it twice in product test totals.
HANDOFF = (
    "LEDGER",
    "tests/protocol/ledger_service/test_act2_royalty.py",
    "test_act2_registered_use_and_one_block_split",
)
POC = {
    "BORDER": HANDOFF,
    "ROYALTY": HANDOFF,
    "WORKFLOW": (
        "NODE",
        "tests/protocol/node/test_stage2_mandate_gate_counters.py",
        "test_workflow_approval_fallback_and_scoped_retry",
    ),
    "RIGHTS": (
        "GATE",
        "tests/protocol/gate/test_gate_matrix.py",
        "test_rights_quote_withdrawal_and_reauthorization",
    ),
}


def required(topic):
    if topic in SDK:
        filename, tests = SDK[topic]
        refs = ["sdk:" + filename + "::" + t for t in tests]
        if topic == "ROUTE":
            refs.extend("poc:" + node for node in PEER_REQUIRED)
        return refs
    _, path, name = POC[topic]
    return ["poc:" + path + "::" + name]


def check_output(output, expected):
    passed = re.findall(r"^(tests/\S+::\S+)\s+PASSED(?:\s|$)", output, re.MULTILINE)
    for node in expected:
        if passed.count(node) != 1:
            raise ValueError(f"missing or ambiguous PASS for {node}")


def execute(root: Path, env, argv, expected):
    run = subprocess.run(
        argv, check=False, cwd=root, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
    )
    print(run.stdout, flush=True)
    run.check_returncode()
    check_output(run.stdout, expected)


def test_env():
    return {
        k: v
        for k, v in os.environ.items()
        if k not in {"PYTHONPATH", "PYTEST_ADDOPTS", "K", "WP_PYTEST_ARGS"}
    }


def verify_peer(poc):
    """Exercise the receiving service directly without installing the starter SDK."""
    execute(
        poc,
        dict(test_env(), K=PEER_CASE, WP_PYTEST_ARGS="-vv --color=no"),
        ["python3", "-B", "tools/wp_check.py", "NODE", "--no-ownership", "--no-lint"],
        PEER_REQUIRED,
    )


def verify(sdk, poc):
    env = test_env()
    expected = [
        ref.removeprefix("sdk:") for topic in SDK for ref in required(topic) if ref.startswith("sdk:")
    ]
    execute(
        sdk,
        env,
        [
            sys.executable,
            "-B",
            "-m",
            "pytest",
            "-p",
            "no:cacheprovider",
            "-vv",
            "--color=no",
            CROSS,
            ECONOMIC,
        ],
        expected,
    )
    verify_peer(poc)
    for wp, path, name in sorted(set(POC.values())):
        # LEDGER has a second pytest command for journal fixtures. Keep that
        # command nonempty without counting it as another composition.
        selector = name + (" or test_fixture_identity" if wp == "LEDGER" else "")
        execute(
            poc,
            dict(env, K=selector, WP_PYTEST_ARGS="-vv --color=no"),
            ["python3", "-B", "tools/wp_check.py", wp, "--no-ownership", "--no-lint"],
            [path + "::" + name],
        )
    print(
        f"Verified {len(expected)} SDK and {len(set(POC.values())) + len(PEER_REQUIRED)} OpenStay cases across "
        f"{len(SDK) + len(POC)} local subsets.",
        flush=True,
    )
