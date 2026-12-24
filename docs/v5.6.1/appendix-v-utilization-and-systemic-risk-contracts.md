# Appendix V — Utilization and systemic-risk contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix U — Stewardship and resource contracts](appendix-u-stewardship-and-resource-contracts.md) · [Contents](README.md) · [Appendix W — Voluntary migration contracts →](appendix-w-voluntary-migration-contracts.md)

<a id="page-579"></a>

## Appendix V.1 / policies, events and exposure

<sub>[PDF page 579](wwaa-master-specification-v5.6.1.pdf#page=601) · section key `systemic_records`</sub>

**Proposed v5.6.1 application** · [178a / Keep obligations distinct from postings](11-utilization-and-systemic-economics.md#page-178a)

Reference field groups extend the existing shared envelopes; they do not create a second ledger or another trust root.

| Record / scoped key | Required binding |
| --- | --- |
| utilization_policy / issuer + digest | Eligible service kind/unit, evidence profile, active-state test, population/dedup scope, attribution rule, source rights, revision and effective interval. |
| utilization_event / authority + utilization_event_id | Service ID, request/result or meter digest, usage_policy_digest, contribution revisions/epochs, event/record times, admitted quantity and evaluator; optional preallocated allocation_operation_id, never a future allocation/result digest. |
| carrying_policy / issuer + asset/service + revision | Accepted rate/base/clock/rounding/cap and beneficiary. For indexed assets also bind IDX policy/generation, aggregate share and Commons numerators, guaranteed bounds and conversion/migration authority. Legacy exclusions are not fresh indexed semantics. |
| risk_assessment / assessor + snapshot_id | Covered obligation set and loss basis, scope/population, typed evidence graph/version, uncertainty, common-failure scenarios, collateral/coverage limits, policy and review state. |
| reserve / VOUCH authority + reservation_id | Accepted contract and risk-assessment digest, exact asset/exponent/amount, responsible principal, covered obligations, priority, no-double-pledge fence and release/claim authority. |
| disposition / decision authority + decision_id | Claim/evidence, duty and causal finding, parties, response/appeal state, finite award, funded bond/coverage slices, beneficiaries, posting key and outstanding shortfall. |

**LEGACY SIMPLE-SEGMENT FIXTURE / NOT THE CHAPTER 39 INDEX**

```
carrying_segment = {
  "profile": "VOUCH-SYSTEMIC/1.0", "subprofile": "carry-segment-v1",
  "authority_id": "fixture:ledger", "account_id": "fixture:a",
  "asset_id": "knc:fixture:claim", "exponent": 6,
  "policy_digest": "<adopted-policy>", "balance_version": 17,
  "start": "2026-11-20T00:00:00Z", "end": "2026-11-21T00:00:00Z",
  "eligible_units": "1000000000", "fee_units": "1000000",
  "rate_numerator": "1", "rate_denominator": "1000",
  "period_seconds": 86400, "carry_in": "0", "carry_out": "0",
  "collector_account_id": "fixture:collector",
  "operation_id": "fixture:accrual-17", "prior_cursor_digest": "<prior>"
}
```

Canonical policy/accepted-contract bytes precede event and assessment digests; reservations bind earlier records. Earned allocations bind earlier utilization/work/stewardship evidence, never the reverse. Dispositions bind evidence and funded reserves; receipts bind results. Do not hash a future allocation or receipt back into its policy, assessment or utilization payload. Monetary values remain integer strings; financial state and evidence state stay separate.

<a id="page-580"></a>

## Appendix V.2 / accrue, reserve and recover

<sub>[PDF page 580](wwaa-master-specification-v5.6.1.pdf#page=602) · section key `systemic_atomicity`</sub>

The owner of each balance or capacity makes its own atomic decision; cross-authority recovery preserves uncertainty.

**LEGACY SIMPLE-ACCRUAL PATH / CHAPTER 39 ADDS INDEXED VALUE**

```
BEGIN; -- reference authority-local operation; not a production migration
  op = claim_scoped_operation(principal, key, canonical_request_digest)
  if replay: return_authorized_status_of(op)  -- no second effect
  account = lock_account_and_accrual_cursor(asset, account_id)
  policy = require_adopted_policy_and_expected_fence(request.policy)
  segments = split_at_balance_policy_and_scheduled_posting_boundaries()
  for segment in segments:
      require_valid_monotonic_interval_and_exact_integer_bounds(segment)
      fee, carry = evaluate_pinned_rate_and_rounding(segment)
      require_unencumbered_eligible_funds_and_fractional_fee_reserve()
      append_balanced_transfer(holder, collector, asset, fee)
      advance_unique_cursor(segment.end, carry, balance_version)
  apply_requested_transfer_or_hold_under_its_own_limits()
  append_event_and_outbox(op, account_version, policy.digest)
COMMIT;

# New covered service admission is a distinct operation.
assessment = verify_frozen_assessment_and_scope(accepted_contract)
require_no_unresolved_critical_coverage_or_asset_mismatch(assessment)
reserve_local_usable_collateral_once(assessment, original_operation_key)
persist_external_coverage_intent_before_contacting_its_authority()
# Unknown external confirmation stays UNKNOWN; do not issue as fully covered.
# Reconcile the original operation; timeout does not release admitted exposure.
```

| Boundary | Required implementation rule |
| --- | --- |
| Local ledger and cursor | Composite tenant/issuer/asset keys; controlled routines and finite types; unique operation and processed interval. Serialize competing balance/policy mutations. |
| Coverage and liability registry | One pledged collateral slice cannot fund two active risks. Holdback, expiry and coverage exhaustion remain explicit; an expiring lease does not erase an unsettled claim. |
| Corrections | Append reviewed reversals/adjustments. Do not rewrite a past rate, invent a sponsor balance, or debit a beneficiary that never accepted the corrected obligation. |
| Restore/migration | Recover cursor, fractional carry, accepted rates, outstanding claims, original external operations and fences. Old writers cannot resume after migration. |

Chapter 39 and Appendix BC replace this accrual segment for the indexed profile while preserving operation, reservation and recovery fences. PostgreSQL serializable failures require whole-transaction retry; neither remote signatures nor local SQL make issuers atomic. \[[269](references.md#ref-269)\]

<a id="page-581"></a>

## Appendix V.3 / economic and authority fixtures

<sub>[PDF page 581](wwaa-master-specification-v5.6.1.pdf#page=603) · section key `systemic_fixtures`</sub>

These tests qualify the proposed profile; passing arithmetic alone does not validate the incentive model or a physical claim.

| Fixture / requirements | Required outcome |
| --- | --- |
| SYS-T01 / 001–004 | Exchange human/robot, employer and manufacturer labels while keeping task evidence and authority unchanged: no merit/reward change. An unauthorized actor remains unauthorized. |
| SYS-T02 / 005–008 | Replay one use through 1,000 wrappers: one admitted event/pool; random bytes create no royalty. Keep permitted local archival data outside public-listing fees. |
| SYS-T03 / 009–012 | Legacy separate-series fixture only: 1,000 eligible plus 500 exempt escrow at 0.1% gives fee 1, balance 999, escrow 500, collector 1. No free par round-trip to the new indexed asset; use IDX/HLD fixtures there. |
| SYS-T04 / 011–012 | Legacy simple segment: half-day accrual then 100 transfer gives 0.5 + 0.44975 fees, closing 899.05025. Replay is unchanged; changed body conflicts. Chapter 39 retains exact indexed fractions instead. |
| SYS-T05 / 013–015, 024 | Shared exchange/insurer, isolated true owner, hidden fiat flows and common firmware produce differentiated evidence/uncertainty. No cluster score causes an automatic debit or disclosure. |
| SYS-T06 / 016–017 | A 500-unit loop earns no external-demand rebate. A valid 100-unit external service can consume at most its accepted 2-unit award and the remaining sponsor budget. |
| SYS-T07 / 018–019 | E = 1,000,000, c = 0.60 gives 112,000 under the example. Ten relabeled wallets stay grouped; ten demonstrably independent scenarios give 40,720 only under the stated assumptions. |
| SYS-T08 / 020–022 | 15,000 award against 10,000 available bond recovers at most 10,000; 5,000 stays outstanding unless separately funded. Concurrent claims cannot double-spend collateral. |
| SYS-T09 / 023–026 | Run scarce telemetry, coalition wash traffic, capital flight, provider exit and insurer failure. Publish observed cost/access/concentration/error effects, including results contrary to the hypothesis. |

Fault injection must include crash after fee posting, stale policy activation, restore behind a cursor, account splitting at a rounding boundary, a lost coverage response, an expired but claimed bond, and incompatible risk snapshots. Assertions cover money and recoverability independently from the service's operational state.

The reference arithmetic fixtures are exact. Production qualification still needs concurrent SQL tests, protected signer/policy boundaries, external-rail reconciliation and measured adversarial pilots. No example here licenses a real debit, external asset seizure or new ownership claim.

[← Appendix U — Stewardship and resource contracts](appendix-u-stewardship-and-resource-contracts.md) · [Contents](README.md) · [Appendix W — Voluntary migration contracts →](appendix-w-voluntary-migration-contracts.md)
