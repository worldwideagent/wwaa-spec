# Appendix J — Commons and interoperability contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix I — WWAAA runtime profile](appendix-i-wwaaa-runtime-profile.md) · [Contents](README.md) · [Appendix K — Compute contracts →](appendix-k-compute-contracts.md)

<a id="page-531"></a>

## Appendix J.1 / reserve and award records

<sub>[PDF page 531](wwaa-master-specification-v5.6.1.pdf#page=551) · section key `commons_records`</sub>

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

<a id="page-532"></a>

## Appendix J.2 / monetary policy activation

<sub>[PDF page 532](wwaa-master-specification-v5.6.1.pdf#page=552) · section key `commons_policy_contract`</sub>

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

<sub>[PDF page 533](wwaa-master-specification-v5.6.1.pdf#page=553) · section key `interop_contract`</sub>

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

<sub>[PDF page 534](wwaa-master-specification-v5.6.1.pdf#page=554) · section key `model_reproduction`</sub>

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

[← Appendix I — WWAAA runtime profile](appendix-i-wwaaa-runtime-profile.md) · [Contents](README.md) · [Appendix K — Compute contracts →](appendix-k-compute-contracts.md)
