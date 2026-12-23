---

# Appendix J — Commons and interoperability contracts

[← Appendix I — WWAAA runtime profile](appendix-i-wwaaa-runtime-profile.md#page-529) · [Contents](README.md#contents) · [Appendix K — Compute contracts →](appendix-k-compute-contracts.md#page-535)

<a id="page-531"></a>

## Appendix J.1 / reserve and award records

<sub>[PDF page 531](../wwaa-master-specification-v5.6.3.pdf#page=606) · section key `commons_records`</sub>

Extend the existing authority with typed records and controlled transitions; the four-table ledger remains the monetary journal.

| Record | Minimum binding |
| --- | --- |
| Instrument / policy revision | Issuer and asset identity, unit exponent, holder rights, reserve priority, dilution rules, allowed assets, fees, limits, activation authority and digest. |
| Custody / reserve position | Custodian account, asset/quantity, ownership and restrictions, confirmations, encumbrances, pricing/FX source, valuation time, haircut and horizon. |
| Supply / award event | Mint or transfer origin, authorized epoch, unit amount, beneficiary/claim lot, vesting terms, cancellation rights and journal/token references. |
| Redemption operation | Stable operation/request digests, eligible unit reservation, accepted quote, cash reservation, conversion/payout references and observed state. |
| Reward qualification | Exact service/evidence window, related-party assessment, qualified units, caps, audit sample, decision and contest outcome. |
| Reserve publication | Snapshot ID, policy version, asset positions, senior liabilities, committed unit claims, liquidity horizon, exceptions and independent assurance scope. |

**COMMON TRANSACTION SHAPE / UNIQUE KEYS DO NOT REPLACE FINITE-POOL CHECKS**

```
BEGIN
  claim_operation_key(tenant, principal, kind, key, request_digest)
  lock_policy_epoch_and_affected_budget_rows_in_order()
  require_active_policy_and_authorized_actor()
  verify_asset_scope_funding_eligibility_and_capacity()
  append_balanced_postings_and_linked_immutable_decision()
  advance_fenced_operational_projection()
  append_outbox_event()
COMMIT
# Remote custody, market and payout effects run after commit.
# Reconcile UNKNOWN observations using the same operation identity.
```

Supply evidence must reconcile authorized mints, burns, transfers, locked units and unminted irrevocable awards. Moving units from locked to unlocked does not mint them again. A matching grant issued into source suspense is counted even before its beneficiary claims it, unless the instrument explicitly defines a different contingent right and reports it separately.

Example checks: one grant cannot fund both a research award and KNC support; one custody position cannot back two entities' liabilities; a cancelled quote cannot release cash still tied to an uncertain payout; a metadata refresh cannot rewrite an accepted beneficiary mandate.

<a id="page-531a"></a>

## Evidence for one daily cut

**Appendix J  /  Observation contract** · [Folio 531a](../wwaa-master-specification-v5.6.3.pdf#page=607) · v5.6.2 review

**LIQ-022   Emit a versioned, read-only record. A verifier must be able to reconstruct the same cut from authorized source material without seeing raw private work in a public report.**

| Required field group | Minimum binding |
| --- | --- |
| Identity | schema, profile revision, series and branch, observer ID, policy and service basket digests, start inclusive, end exclusive, vintage, prior digest |
| Completeness | Final contiguous positions per owner, checkpoint references, missing ranges, maturity and correction policy, oldest open claim |
| Balances | Index, share total, F, H, B, X, collectors and residuals, outstanding units, covered liabilities and minimum headroom |
| Service | Qualified sale lineage root, excluded counts by reason, eligible SVUs and turnover, price quantiles, actual costs, retained amount |
| Market quality | Distinct control bounds, share of backfill, concentration, unmatched demand, refusals, unserved age, worker capacity and queue latency |
| Diagnostic | V* version and bounds, W series, H* and B* method, g and price range, state, trigger streak, stop reasons, shadow recommendation |
| Authority | mode OBSERVE, zero posting rights, no executable balance deltas, authenticated evidence seal and access policy |

### Canonical record handling

Use exact nonnegative integer strings for balances and scaled ratios with explicit denominators. Use tagged nulls for unavailable prices. Reject ambiguous units and unknown critical fields. Revision n + 1 cites n and the correction event. A missing question is different from a measured zero.

### Privacy and availability

Publish aggregates above the agreed disclosure threshold. Suppress small cells and cross-period differencing. Keep authorized evidence retrievable for the challenge window and test retrieval after migration. If evidence expires, mark the affected diagnostic unavailable.

> An observation digest pins the record. It grants neither a mandate nor access to the underlying data.

[Economic review index](README.md#liquidity) · [Next insert 531b](#page-531b)

---

<a id="page-531b"></a>

## A cut must be reproducible

**Appendix J  /  Review and execution** · [Folio 531b](../wwaa-master-specification-v5.6.3.pdf#page=608) · v5.6.2 review

**A daily observation is a versioned view of decentralized authorities. Global wall-clock order is unnecessary. Each owner must expose a sufficient, consistent cutoff and a way to identify gaps.**

### Reference observer procedure

```text
1   Resolve series, policy and prior accepted cut
2   Verify owner positions and reconstruct restricted stocks
3   Classify root sales, funding origin, corrections and eligibility
4   Freeze cohort, apply quality checks and measure uncertainty
5   Evaluate stop rules before direction or smoothing
6   Publish evidence, reasons and any shadow-only comparison
```

LIQ-023   For missing positions, unknown beneficiary overlap, policy mismatch, stale price evidence or a failed balance proof, publish a reason-coded stop. Do not impute zero demand. Concurrent observers producing different roots for the same pinned inputs must retain both traces and pause dependent experiments.

### Laboratory policy manifest

| Parameter | Illustrative rule, subject to calibration |
| --- | --- |
| Observation and lag | 24-hour UTC cuts. Apply the accepted service-specific finality and reversal windows. Mature receipts before inclusion. |
| Concentration | Predeclare minimum independent buyers, providers and venues, maximum weight per control group, and minimum market depth. Unset limits block classification. |
| Uncertainty | Test plausible speed and holding-time bounds. Remove each influential control group and recompute. An unstable classification stays in review. |
| Shadow ledger | Separate namespace, no executable keys, no spendable claims, no publication as an active balance. Trace every input vintage and change of policy. |

> The kit’s Lane C message is an unsigned draft. A valid upload still requires the receiving node’s current schema, approvals and signature.

[Economic review index](README.md#liquidity) · [Next insert 553b](appendix-p-implementation-audit.md#page-553b)

---

<a id="page-532"></a>

## Appendix J.2 / monetary policy activation

<sub>[PDF page 532](../wwaa-master-specification-v5.6.3.pdf#page=609) · section key `commons_policy_contract`</sub>

**Proposed v5.6.1 application** · [233a / Bound evidence, budgets and price](16-pricing-and-abuse-controls.md#page-233a)

The parameter set becomes a versioned experiment with explicit budgets, measurement definitions and change control.

**PRIOR SCENARIO / WHOLE MODEL UNITS / NOT ACTIVATED POLICY**

```
{
  "profile": "vouch-commons-research-v0",
  "instrument_id": "example:commons:knc-v0",
  "reference_asset": "fiat:USD",
  "pricing_exponent": 6,
  "initial_unit_claims": "100000000",
  "initial_reserve_usd": "5000000",
  "clock_weight": "0.30", "usage_weight": "0.70",
  "bootstrap_cap_units": "50000000",
  "halving_interval_years": 4,
  "reward_weights": {"creator":"0.35", "operator":"0.45",
                     "audit_and_rfk":"0.20"},
  "tail_mode": "not_binding_in_five_year_example",
  "candidate_proportional_tail": "0.008",
  "exit_fee": "0.015",
  "idle_redistribution_candidate": "0.015",
  "idle_redistribution_in_simulation": false,
  "qualified_usage": "net_external_knowledge_value",
  "usage_tariff": "knowledge-commons-70-28-1-1",
  "usage_exclusions": ["related_parties", "linked_compute_jobs"],
  "market_price_source": "explicit_scenario_input",
  "mint_approval": "fenced_epoch_decision",
  "reserve_snapshot": "required_before_redemption_quote"
}
```

The human-readable example is not a token contract or deployment-ready schema. Annual target vectors, scenario donations, costs, redemptions, market prices and valuation losses are separate required model inputs. Production journal amounts use canonical integer asset units; model-level decimal quantities cannot bypass the ledger's rounding and overflow rules. These whole-model-unit inputs reproduce the earlier scenario; clock/tail/reward percentages do not authorize new utilization royalties. New policies require their own eligible events, schema and governance.

Activate a new revision through the governing instrument's authority and notice process. Pin the accepted policy to existing grants and redemption quotes. Replay an epoch with the same key/digest to recover its result; reject a changed-body replay. Do not retroactively replace claim, vesting or fee terms with a more favorable simulation.

Instrument identity must include its issuer and actual network/contract where applicable. KNC is a working symbol in this proposal; ticker equality does not identify the same asset. Backing snapshots and new policies are auditable records, not permission to spend segregated liabilities.

<a id="page-533"></a>

## Appendix J.3 / NANDA and x402 mapping

<sub>[PDF page 533](../wwaa-master-specification-v5.6.3.pdf#page=610) · section key `interop_contract`</sub>

Publish an adapter profile that identifies what is native, what is proposed and what each verification result actually establishes.

| External artifact | Proposed mapping / test |
| --- | --- |
| Catalog / card extension | Publish an approved WWAP manifest URI, supported profile and issuer binding in a permitted namespaced extension. Public extensions contain no secrets, private requests or undisclosed corpus metadata. |
| NANDA resolution evidence | Pin source/version and verification policy. Current Index v2 trust-contract criteria are proposed; do not assume its fixtures implement response signing, expiry or revocation. \[[90](references.md#ref-90)\] |
| NANDini Data Facts | Retain dataset access, integrity and freshness semantics. A dataset grant does not authorize a paid service, external disclosure or SPINE promotion. \[[88](references.md#ref-88)\] |
| x402 HTTP v2 | PAYMENT-REQUIRED carries requirements; PAYMENT-SIGNATURE carries the selected authorization; PAYMENT-RESPONSE reports payment outcome. Bind them to WWAP request/quote/result IDs through a declared extension or adapter record. \[[96](references.md#ref-96)\] |
| Scheme / network / flow | Pin all three. auth-capture escrow can authorize/hold then capture or void; its authorization flow charges after execution. Batch settlement has distinct commitment/redemption timing. \[[97](references.md#ref-97), [98](references.md#ref-98)\] |
| VOUCH operation | Map amounts/asset IDs and provider observations without converting verification or a broadcast into stronger finality. A result and receipt remain independently validated. |

An adapter must not claim authorize/capture, refund, or atomic delivery if its selected network binding cannot supply that behavior. Preserve the provider idempotency domain and recovery lifetime. If a facilitator reports settlement pending, retain the original economic operation and reconcile it; rediscovery of another route cannot erase the outstanding exposure.

Conformance fixtures: locator/key substitution, expired descriptor, re-registration, wrong dataset audience, unsupported payment flow, duplicate or changed-body retry, crash after accepted charge, partial capture/refund and withdrawal concurrent with local promotion. Record whether the test uses a real endpoint/provider or a simulator.

<a id="page-534"></a>

## Appendix J.4 / reproducing the scenarios

<sub>[PDF page 534](../wwaa-master-specification-v5.6.3.pdf#page=611) · section key `model_reproduction`</sub>

A compact reference loop makes the economic illustration inspectable without relying on a chart or a price narrative.

**ILLUSTRATIVE PYTHON / QUANTITIES AND ANNUAL ORDER MATCH THE TABLES**

```
from decimal import Decimal as D
G = [12, 65, 280, 950, 2600]           # USD millions
donations = [15, 45, 110, 200, 300]    # USD millions
targets = [15, 65, 280, 950, 2600]     # explicit scenario choice
caps = [50, 50, 50, 50, 25]           # million unit claims
prices = [D(".20"), D(".50"), D("1.15"), D("2.20"), D("4")]
exits = [10, 12, 15, 12, 10]          # million units; inferred
R, N = D(5), D(100)
for g, donation, target, cap, price, exit_units in zip(
        G, donations, targets, caps, prices, exits):
    g, donation, target, cap, x = map(D,
        (g, donation, target, cap, exit_units))
    assert target > 0 and price > 0
    u = max(D(0), min(D(1), g/target))
    mint = cap*(D(".30") + D(".70")*u)
    burn = D(".01")*g/price
    pre_n = N + mint - burn
    pre_r = R + donation + D(".01")*g + D(".04")*R
    assert pre_n > x >= 0 and pre_r >= 0
    payout = D(".985")*x*pre_r/pre_n
    R, N = pre_r-payout, pre_n-x
    print(R, N, R/N)
# No-later-donation input: donations = [0] * 5
# Low demand also uses: G = [D(".20") * g for g in G]
# All monetary/supply vectors here use millions; R/N remains $/unit.
```

For the cost case, first set donations to zero, then subtract D(1) from pre_r each year: one unit here is $1 million. Yield still uses the opening reserve. For zero activity, set G, donations and yield to zero, retaining clock issuance and the unit-exit schedule. For a valuation shock, reduce available reserve before calculating yield and accepting new quotes.

This loop verifies aggregate arithmetic only. Production needs canonical integer amounts, rounding rules, complete liability reconciliation, grant eligibility, issuance authority, reserve and unit reservations, concurrent quote acceptance and external settlement recovery. Scenario parameters are not authorized operational policy.

[← Appendix I — WWAAA runtime profile](appendix-i-wwaaa-runtime-profile.md#page-529) · [Contents](README.md#contents) · [Appendix K — Compute contracts →](appendix-k-compute-contracts.md#page-535)

