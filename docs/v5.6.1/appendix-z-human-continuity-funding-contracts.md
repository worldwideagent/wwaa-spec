# Appendix Z — Human Continuity funding contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix Y — Care eligibility and continuity contracts](appendix-y-care-eligibility-and-continuity-contracts.md) · [Contents](README.md) · [Appendix AA — Enclave policy contracts →](appendix-aa-enclave-policy-contracts.md)

<a id="page-591"></a>

## Appendix Z.1 / budgets, authorizations and recovery

<sub>[PDF page 591](wwaa-master-specification-v5.6.1.pdf#page=613) · section key `hce_records`</sub>

**Proposed v5.6.1 application** · [335a / Protect people and physical custody](27-planetary-stewardship-and-resources.md#page-335a)

These are required record meanings and transaction boundaries; production schemas still need complete types and validation.

**AUTHORIZATION CONTRACT / INTEGER AMOUNT STRINGS**

```
service_authorization = {
  profile: "VOUCH-CONTINUITY/1.0", program_id, funding_lot_id,
  authorization_id, asset_id, exponent, max_amount,
  service_scope_digest, service_terms_digest, allocation_policy_digest,
  valid_window, policy_revision, accepted_funding_fence
}
authorization_state = {
  authorization_id, remaining_amount, active_reserved_amount,
  state_version, current_funding_fence
}
# funding_binding_digest covers the immutable authorization contract.
# Exclude signatures, its own digest and future service/allocation/receipt hashes.
# Unreserved = remaining_amount - active_reserved_amount; never negative.
```

| Record | Required binding |
| --- | --- |
| program_policy | Instrument/authority, restrictions, source rules, custody, asset registry, spending/valuation rule, buffer, service priorities, appeal/bridge authority and prospective activation. |
| source_lot / appropriation | Original collection/contribution operation, actual asset, amount, eligibility/restrictions, prior allocations, decision authority and source/funding fence. |
| care allocation | Authorization and exclusive reservation, accepted contract, utilization_event_id/digest, care_service_binding_digest, quantity, payees and allocation policy. Consume the same reserved slice once. |
| forecast / shortfall case | As-of data, horizon, service cohort/cost assumptions, asset/liquidity/FX basis, stresses, existing obligations, gap, authorized response and actual bridge funding. |

**EXCLUSIVE PER-ORDER RESERVATION / ACKNOWLEDGE BEFORE SERVICE ACCEPTANCE**

```
funding_reservation = {
  profile: "VOUCH-CONTINUITY/1.0", funding_reservation_id,
  authorization_id, funding_binding_digest,
  service_order_id, service_order_revision, order_intent_digest,
  asset_id, exponent, max_amount, service_scope_digest,
  allocation_policy_digest, reservation_terms_digest
}
# funding_reservation_digest excludes signatures/self, mutable state
# and later acceptance/use/allocation/receipt hashes. Order intent
# pins earlier proposed terms, excluding reservation/acceptance hashes.
# reservation_state retains remaining_amount, version and original operation.
```

Amendments create new accepted immutable revisions; spending changes separate state. Allocation reduces parent remaining_amount, active_reserved_amount and child remaining_amount together. Child reservations carve the parent pool, never add backing. Unknown effects prevent blind expiry release. Customer data and payment instructions retain independent authority.

<a id="page-592"></a>

## Appendix Z.2 / funding acceptance fixtures

<sub>[PDF page 592](wwaa-master-specification-v5.6.1.pdf#page=614) · section key `hce_fixtures`</sub>

Retain expected durable records and exact amounts, including the uncertainty and unmet-need outcomes.

| Fixture / requirements | Required result |
| --- | --- |
| HCE-T01 / 001–005 | Unknown program, wrong issuer/asset, unsupported restriction or KNC-as-own-backing is rejected. Recipient status creates no provider fee or universal asset claim. |
| HCE-T02 / 006–008 | Replay and concurrent source-lot earmarks allocate once. Gross recovery 400,000 less prior 300,000 leaves 100,000; 20% HCE share is 20,000, not 80,000. |
| HCE-T03 / 009–012 | Illiquid gain, unconfirmed donation and projected slashing are excluded from spendable holds. Inflation/FX and return/care correlation remain visible in forecasts. |
| HCE-T04 / 010, 013–014 | Two 700-unit orders race on one 1,000-unit envelope: only one gets a reservation/acceptance. Child holds do not create another 700-unit debit. Annual assets close 10,800,000; the 350,000 internal transfer is not external income. |
| HCE-T05 / 015 | Lose reservation ACK, crash before dispatch, time out payout or replay callbacks: recover original operations. No acceptance without confirmed reserved funding, duplicate payout or premature release. |
| HCE-T06 / 016–018 | Recipient cannot work, loses a key or appeals: do not cancel eligibility or redirect money to a guardian. Fund the declared continuity path; record any capacity gap. An unperformed coordination fee does not accrue. |
| HCE-T07 / 019–022 | Conflicted approvals, purpose changes and attempts to consume protected bonds fail. Evidence of signed accounting alone cannot certify custody or justify unrestricted asset reuse. |
| HCE-T08 / 023–024 | Stress cash closes at 105,000 and 25,800; gaps to 500,000 are 395,000 and 474,200. No fabricated funds erase the gaps; prospective response and existing obligations remain separately recorded. |

**REFERENCE TRANSACTION / SERIALIZABLE OR EQUIVALENT FENCING**

```
BEGIN VOUCH_authority_transaction
  claim_original_operation_and_payload(); lock_affected_funding_records()
  # SOURCE: verify priority/purpose; allocate the eligible source lot once.
  # RESERVE_ORDER: claim unique order revision; reserve only unreserved funds.
  # ALLOCATE_USE: verify bound reservation and unique use; consume its slice.
  assert_balanced_postings_and_disjoint_limits(); append_decision()
  persist_original_external_operation(); enqueue_outbox()
COMMIT
# Durable reservation ACK precedes CARE acceptance; independent owners use sagas.
```

Use exact registered units and rational factors. Test rounding, overflow, amendment, partial use and cancellation. Release unspent reservations only after unresolved service/external effects are discharged; a lease expiry alone is insufficient.

Profile conformance requires implementation evidence. These examples do not certify endowment solvency, care outcomes, custodial law or an investment return. Keep each actual operating profile and source revision pinned.

[← Appendix Y — Care eligibility and continuity contracts](appendix-y-care-eligibility-and-continuity-contracts.md) · [Contents](README.md) · [Appendix AA — Enclave policy contracts →](appendix-aa-enclave-policy-contracts.md)
