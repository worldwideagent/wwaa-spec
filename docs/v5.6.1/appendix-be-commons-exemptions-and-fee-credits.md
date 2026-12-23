# Appendix BE — Commons exemptions and fee credits

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix BD — Hold contracts and lifecycle](appendix-bd-hold-contracts-and-lifecycle.md) · [Contents](README.md) · [Appendix BF — Integrated decay fixtures →](appendix-bf-integrated-decay-fixtures.md)

<a id="page-651"></a>

## Appendix BE.1 / purpose admission and fee-credit records

<sub>[PDF page 651](wwaa-master-specification-v5.6.1.pdf#page=673) · section key `v55_commons_records`</sub>

**Proposed v5.6.1 application** · [505a / Preserve the claim through delay](39-conserved-decay-and-protected-commitments.md#page-505a)

These field groups define responsibilities; canonical encodings and cross-owner admission still require implementation.

**SCOPED RECORD GROUPS / NOT A NEW ISSUER OR GLOBAL TRUST ROOT**

```
ExemptPoolPolicy {
  pool_id, asset_id, authority_policy_cid, purpose_policy_cid,
  account_class: NON_REDEEMABLE_COMMONS, activation_epoch,
  no_depositor_redemption, retained_rights_review_ref,
  permitted_disbursement_kinds, conflict_review_policy,
  custody_ref, program_budget_refs, private_outflow_profile
}
PublicDisbursement {
  original_operation, source_pool, authority_decision, purpose,
  beneficiary_or_provider_ref, asset_id, funded_allocation_ref,
  private_claim_or_delivery_state, index_epoch, private_shares,
  commons_debit_numerator, carry_sponsor_ref, source_origin_ref
}
DecayCredit {
  original_operation, accepted_fee_policy_cid, asset_id,
  share_position_refs, nonoverlapping_interval_allocations,
  accounted_index_refs, commons_accrual_ref, purpose_allocation,
  eligible_numerator, consumed_numerator, residual_numerator,
  allowed_fee_component, status, correction_parent
}
# No private redemption API on ExemptPoolPolicy.
# No raw care records or transferable credit token in DecayCredit.
# Every fee credit names the already admitted money/purpose source.
```

Admission verifies actual purpose authority and the absence of a private return entitlement. Credit consumption verifies interval exclusivity, exact accrued value, destination compatibility and the existing original operation. A unique row ID does not detect two differently named records claiming the same share-time interval.

Use durable intent and acknowledgements when program, fund custodian and settlement owner differ. UNKNOWN disbursement or credit consumption retains the existing reservation; no relay retry, profile migration or new receipt identifier permits a second payment.

Private case evidence stays under CARE disclosure rules. The public ledger needs the permitted funding/purpose decision and amounts, not a recipient’s clinical details. Exact numerator and share conversions follow Chapter 39’s index contract.

<a id="page-652"></a>

## Appendix BE.2 / Commons and fee-credit acceptance fixtures

<sub>[PDF page 652](wwaa-master-specification-v5.6.1.pdf#page=674) · section key `v55_commons_fixtures`</sub>

Specified checks for a future implementation; this publication has not executed a live Commons ledger.

| Fixture | Required result |
| --- | --- |
| CMS-T01 / refundable donation | Present a contribution with a private refund or reversion right. Exempt admission fails; preserve the private claim and its required carry rather than deleting the right. |
| CMS-T02 / genuine care payout | Release an authorized earned care payment from an exempt pool. The exact public numerator debit matches private shares; accepted face value and separate carry funding are preserved. |
| CMS-T03 / private award control | A donor or conflicted issuer requests a self-directed public award. Apply the independent conflict/eligibility authority and finite budget; signatures alone cannot establish a valid public-purpose outcome. |
| CMS-T04 / overlapping credit | Submit differently named credit records over the same underlying share-time interval, including parent-bond and lien views. Consume the allocation once; reject overlap without reversing unrelated duties. |
| CMS-T05 / restricted fee destination | Offer a carry credit against already earned audit, upstream or care amounts. Preserve those allocations; only an expressly compatible uncommitted Commons charge may be offset. |
| CMS-T06 / insufficient or excess credit | Exercise zero, partial and excess eligible credit. Additional fee stays nonnegative, excess accrual stays Commons-owned, fractional units persist, and no new private refund appears. |
| CMS-T07 / retry after uncertainty | Lose the acknowledgement after credit consumption and provider payout. Reconcile the original operation; a new attempt cannot spend the credit or protected reserve again. |
| CMS-T08 / fee-base and horizon drift | Change gross/net base, payer allocation, eligible bond slice, horizon or rate after approval. Reject or obtain valid renewed authority and funding; the clean all-in ceiling never expands silently. |

Also retain the prior HCE shortfall, source-provenance, refund, care-access, allowance, phase-transition and disputed-payout fixtures. A fee-credit improvement cannot weaken an existing owner’s admission or recovery rule.

These fixtures test the stated contract. They do not prove absence of concealed common control, legal enforceability, future purchasing power or permanent solvency.

[← Appendix BD — Hold contracts and lifecycle](appendix-bd-hold-contracts-and-lifecycle.md) · [Contents](README.md) · [Appendix BF — Integrated decay fixtures →](appendix-bf-integrated-decay-fixtures.md)
