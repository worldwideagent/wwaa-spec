# Appendix AO — Attestation warranty and fees

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AN — Attestation privacy and admission](appendix-an-attestation-privacy-and-admission.md) · [Contents](README.md) · [Appendix AP — Attestation integration →](appendix-ap-attestation-integration.md)

<a id="page-621"></a>

## Appendix AO.1 / warranty offers and reserved reliance

<sub>[PDF page 621](wwaa-master-specification-v5.6.1.pdf#page=643) · section key `attest_warranty_records`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](34-fork-conservation-and-inter-branch-continuity.md#page-438a)

The attestation binds earlier liability terms. A later cover offer and owner reservation bind the completed claim and the relying operation.

**RECORD SKETCH / EXISTING RIGHTS, SERVICE AND VOUCH OWNERS**

```
warranty_offer = {offer_id, issuer_or_guarantor_id,
  attestation_digest_or_qualified_commitment, predicate_policy_digest,
  liability_terms_digest, covered_duty_and_event_digest,
  signer_roles_and_liability_mode, beneficiary_rules, asset_id, exponent,
  per_claim_limit_units, aggregate_limit_units, cohort_or_pool_id,
  eligible_reliance_start, eligible_reliance_end, incident_horizon,
  notice_deadline_policy, decay_profile_digest, exclusion_digest,
  reserve_authority_id, dispute_policy_digest, term_cid, expires_at}
coverage_reservation = {original_operation_id, reliance_request_digest,
  warranty_offer_digest, evidence_binding,
  beneficiary_binding, covered_duty_digest, accepted_limit_units,
  asset_id, exponent, liability_horizon, notice_and_release_policy,
  source_reserve_ack_digests, authority_id, fence, status_reference}
warranty_case = {case_id, original_operation_id,
  coverage_reservation_digest, alleged_breach_and_event_time,
  notice_receipt, authorized_hold, evidence_scope, decision_or_appeal,
  award_id, posting_operation_id, unresolved_remainder}
predicate_use_receipt = {utilization_event_id, original_operation_id,
  accepted_predicate_and_profile, validation_result_digest,
  fee_policy_digest, asset_id, exponent, accepted_fee_units,
  allocation_digest, source_origin_bindings, settlement_operation_id}
# Immutable preimages exclude their own digest/signatures and future ACKs.
# An offer cannot be back-referenced by the attestation it already hashes.
# Owner ACKs bind prior reliance_request + offer + authorized reserve intent.
# This assembled reservation receipt later records their ACK digests.
```

**RESERVATION OUTLINE / NO CROSS-AUTHORITY ATOMICITY CLAIM**

```
BEGIN  # actual cover owner; idempotent original relying operation
  lock_pool_and_relevant_policy_caps_in_stable_order()
  verify_offer_terms_authority_status_and_reliance_time()
  limit = min(schedule_limit(now), available_units(), subcap_remaining())
  require(requested_cover_units <= limit)
  reserve_exact_units_once(); append_owner_ack_and_outbox()
COMMIT
# Dispatch requires the actual ACKs, current scope and owner fences.
# Release only confirmed unused rights; preserve timely cases and UNKNOWN.
```

SPINE-ATTEST owns the signed statement and predicate policy. BND references its digest and prior liability_terms_digest; a private commitment needs a qualified binding relation. The client authorizes reliance, the service owns completion, VOUCH owns resources, and DISPUTE owns the accepted case process. A copied offer is not another reserve.

<a id="page-622"></a>

## Appendix AO.2 / finite liability and fee fixtures

<sub>[PDF page 622](wwaa-master-specification-v5.6.1.pdf#page=644) · section key `attest_warranty_fixtures`</sub>

These are implementation acceptance scenarios; arithmetic and document checks do not constitute passed live guarantees.

| Fixture | Required result |
| --- | --- |
| BND-T01 / future key theft | A true presence observation is followed by theft years after its term. No new presence-warranty debit follows merely from the stolen key's fraud. Assess any separately accepted duty independently. BND-001–003,015. |
| BND-T02 / co-signer cascade | Eight several caps are 625 each; two attributable breaches cannot automatically seize all 5,000 or unrelated wallets. Enforce the accepted per-signer and aggregate rules. BND-004–005. |
| BND-T03 / cover overstatement | A pool shows 5,000 total and 3,000 encumbered. A new 2,500 scheduled offer admits at most 2,000 funded units; an aggregate proof or alias adds no capacity. BND-006–010. |
| BND-T04 / concurrent reservation | Two gateways race for the same remaining 2,000, with each requesting 1,500. Both cannot obtain full cover. Preserve original operation, authority ACKs and all asset limits. BND-007–010. |
| BND-T05 / calendar and endpoint | Test exact start/end ticks, calendar-month term expansion, time uncertainty and notice authority. The stated end is exclusive for new reliance; a local clock cannot silently extend coverage. BND-011–013. |
| BND-T06 / tail and unknown payout | A timely pending claim or UNKNOWN bond posting remains scoped and encumbered after expiry. Release confirmed unused capacity only; follow the accepted review/escalation path. BND-013–015,018. |
| BND-T07 / decay arithmetic | C0=5,000,000 at exponent 3 gives 5,000,000 at start, 2,500,000 at exact half and zero at end. Reject invalid time spans/overflow; preserve earlier accepted caps. BND-016–018. |
| BND-T08 / amendment and renewal | A signer shortens an old warranty or renews using its encumbered funds. Reject unauthorized reduction/reuse; link new evidence and terms without resetting old duties. BND-019–020. |
| BND-T09 / repeated predicate fee | Replay a proof through aliases/cache, or add a co-signer/BOM edge. The original accepted use produces no duplicate fee. Failed validation cannot become paid successful use. BND-021–022. |
| BND-T10 / fee conservation | Allocate the 80,000 micro-USD fee as 16,000 + 8 x 8,000. Reject an extra pool, hidden path levy or diversion of protected payments; no merit follows from paying it. BND-023–024. |

Retain exact input bytes, profile/terms/time policies, authoritative reservations, expected state changes, asset-conservation evidence and unresolved conditions. Test privacy-preserving presentation of cover separately from the underlying resource owner's no-reuse invariant.

[← Appendix AN — Attestation privacy and admission](appendix-an-attestation-privacy-and-admission.md) · [Contents](README.md) · [Appendix AP — Attestation integration →](appendix-ap-attestation-integration.md)
