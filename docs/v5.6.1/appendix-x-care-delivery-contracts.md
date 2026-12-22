# Appendix X — Care delivery contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix W — Voluntary migration contracts](appendix-w-voluntary-migration-contracts.md) · [Contents](README.md) · [Appendix Y — Care eligibility and continuity contracts →](appendix-y-care-eligibility-and-continuity-contracts.md)

<a id="page-585"></a>

## Appendix X.1 / care order and service bindings

<sub>[PDF page 585](wwaa-master-specification-v5.6.1.pdf#page=607) · section key `care_contracts`</sub>

**Proposed v5.6.1 application** · [335a / Protect people and physical custody](27-planetary-stewardship-and-resources.md#page-335a)

Reference records compose the eligibility and endowment profiles; required unknown semantics fail before acceptance.

| Record | Required binding |
| --- | --- |
| care_order | Program/authority, opaque case_ref, order/revision, eligibility_decision_digest, service_plan_digest, recipient/support mandate, provider requirements and exact accepted_contract. |
| funding / reservation | Earlier authorization_id/funding_binding_digest, then funding_reservation_id/digest pin prior order intent and its finite amount. Exclude mutable balances/state and future acceptance/use/receipt hashes. Asset, scope, allocation policy and accepted fences remain exact. |
| delivery_manifest | Service/order unit and interval, observations and source times, actual observer roles/conflicts, permitted recipient response, missing evidence and retained private references. |
| service_decision | Expected order revision/fence, evidence/evaluation policy, admitted or unresolved quantity, reason and correction/appeal references. |
| remedy / continuity case | Concern, immediate support plan, independent decision, affected scope, original obligations/holds, finite recovery and protected priorities. |

**SCHEMATIC CONTRACT / FIELD SEMANTICS REQUIRE A PINNED SCHEMA**

```
care_service_binding = {
  profile: "WWAP-CARE/1.0", service_authority_id, program_id,
  case_ref, service_order_id, service_order_revision,
  eligibility_decision_digest, service_plan_digest,
  accepted_contract, authorization_id, funding_binding_digest,
  funding_reservation_id, funding_reservation_digest,
  usage_policy_digest, utilization_event_id, utilization_event_digest,
  unit_profile_digest, admitted_quantity, effective_interval,
  delivery_manifest_digest, evidence_policy_digest,
  evaluation_descriptor_digest, supported_decision_ref,
  role_conflict_assessment_digest, allocation_policy_digest,
  work_use_binding_digest  # optional, already resolved if applicable
}
# Prior order intent -> funding reservation -> accepted care order.
# Evidence -> utilization -> optional work -> care -> allocation -> receipt.
# Intent excludes later acceptance/reservation hashes; use excludes later bindings.
```

Canonicalize typed bodies with explicit domain separation; exclude signatures and self-digests. case_ref is program-scoped and access-controlled, not a public global person ID. supported_decision_ref identifies direct recipient authority or the separately authorized support process, never diagnosis-based control. The evaluation descriptor retains epistemic_kind, evaluation_profile_digest, target_digest, resolution_policy_digest and population_digest under the shared schema. The care binding is restricted; a public settlement view must hide case_ref and precise service intervals under its qualified disclosure profile. Monetary values are integer asset units; care quantities use their own unit profile.

<a id="page-586"></a>

## Appendix X.2 / admit service and recover payout

<sub>[PDF page 586](wwaa-master-specification-v5.6.1.pdf#page=608) · section key `care_atomicity`</sub>

Use local atomic state changes and durable cross-authority work; no database transaction proves a physical visit.

**RECOVERY SKETCH / NOT COMPLETE SQL OR CROSS-AUTHORITY ATOMICITY**

```
# Before ACCEPTED/IN_SERVICE: funding owner durably ACKs this order reservation.
# UNKNOWN -> FUNDING_PENDING; preserve funds and reconcile the original operation.
# At the CARE service authority, under the selected isolation profile:
BEGIN
  op = claim_operation(authority, original_key, request_digest)
  if op.complete:
    COMMIT
    return op.result
  order = lock_order(order_id, expected_revision, expected_fence)
  check_role_scope_plan_and_evidence(order, pinned_versions)
  reserve_unique_service_slice(order, unit_key, quantity)
  # Distinct proposals may overlap; admit only the resolved obligation.
  decision = append_service_decision(evidence, units, uncertainty)
  use = append_utilization_event(decision, usage_policy_digest)
  binding = append_care_binding(use, earlier_plan_and_funding_reservation)
  append_outbox("VOUCH_ADMIT", original_vouch_operation, binding)
  save_operation_result(op, decision, binding)
COMMIT

# At VOUCH, in its own local transaction:
  claim_original_operation_and_validate_same_request()
  lock_reservation_and_authorization_state()
  verify_reservation_scope_fences_and_remaining_money()
  allocation = derive_exact_allocation(binding, accepted_policy)
  consume_reserved_money_once(reservation, allocation)
  persist_payables_and_original_rail_outbox()
# A worker invokes the selected payout rail after commit.
# Timeout -> PAYMENT_UNKNOWN; reconcile that operation, no second pay.
```

| Invariant | Required implementation detail |
| --- | --- |
| Quantity and replay | Tenant/authority composite keys, exact payload digests, immutable decisions and bounded unit slices prevent duplicate obligation consumption. Care admission and funding acceptance can still have different states. |
| Uncertain authorization / payout | Keep promised funds reserved while a reservation, service or external effect is unknown. Lease expiry does not free an obligation or prove no service/payment occurred. |
| Correction and continuity | Append effective-time corrections and authorized financial adjustments. Preserve prior earned payables, original payout keys and replacement-care funding; do not rewrite receipt history. |

The eligibility decision, service-plan review, provider pause, program shortfall and payment failure remain separate state dimensions. Before deployment, specify constraints, privileges, retention, compensation and recovery for every reachable combination.

<a id="page-587"></a>

## Appendix X.3 / care acceptance fixtures

<sub>[PDF page 587](wwaa-master-specification-v5.6.1.pdf#page=609) · section key `care_fixtures`</sub>

Fixtures exercise actual failure boundaries; they do not certify a prototype's clinical or social outcomes.

| Fixture / requirements | Required outcome |
| --- | --- |
| CARE-T01 / 001–004 | Change provider species, employer and device brand with authority/evidence fixed: no merit advantage. Test lower-risk entry or finite pooled coverage. A guardian/provider conflict cannot authorize its own final adjudication. |
| CARE-T02 / 005–008 | Race providers for one meal/order and authorities for one shared funding limit. Exactly one slot/obligation; no aggregate overreservation. Unknown reservation cannot promise funded work or release its encumbrance; changed terms need acceptance. |
| CARE-T03 / 009–013 | Recipient cannot tap, loses phone, is offline or reports coercion. Accepted alternative evidence and bridge support remain reachable; no automatic refusal/fraud finding. |
| CARE-T04 / 010–012 | Replay a thermal reading, activate a phone retained by its supplier, or forge multiple correlated observers. These cannot prove the missing delivery or quality predicate. |
| CARE-T05 / 014–016 | Crawl public routes/receipts, guess low-entropy identifiers and request another case's evidence. No private identity/diagnosis/location exposure beyond the declared privacy profile. |
| CARE-T06 / 017–019 | Replay admitted service and crash before/after provider call. One allocation; original-operation reconciliation; protected funds and earned payables conserve. |
| CARE-T07 / 020–024 | False audit, shared exchange/insurer link, malicious reporter and confirmed neglect. Scoped protection/review, no collective seizure, confidential free reporting, funded restitution priority. |
| CARE-T08 / 023–026 | Suspend a provider, change guardian/dispatcher or lose funding acknowledgement. Continuing eligibility survives; alternative-care obligation and any actual shortfall stay visible. |
| CARE-T09 / 017 / example | The $1,000 envelope equals $880 fulfilment + $40 coordination + $30 audit + $50 restricted remainder; separately posted bonds do not inflate it. |
| CARE-T10 / schema composition | Reject reservation/acceptance hash cycles, future receipt hashes in use, wrong plan/funding/reservation revision, unauthorized payout destination and duplicate work/care charging for one base. |

Retain exact input, policy/plan/authority versions, expected durable events, privacy observation and ledger result for each fixture. Live evaluation additionally needs participant consent, an independent support route and the applicable qualified service authority.

<a id="page-588"></a>

## Appendix X.4 / eligibility survives a provider dispute

<sub>[PDF page 588](wwaa-master-specification-v5.6.1.pdf#page=610) · section key `care_authority_flow`</sub>

A care case has linked decisions, not one universal verified or completed flag.

<a id="figure-28"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=610)** · Figure 28. Support, delivery and money have separate owners. An investigation changes only the states and authorities it actually addresses.

**Text in the figure**

- Recipient support decision
- Needs, preferences and scoped status Independent review and recovery
- HCE / actual funding
- Budget, purpose, asset and limits Restricted reservations
- Accepted care service / authorized scope
- Plan, provider terms, evidence rules and protected funding Consent, recipient choice and bounded disclosure
- Delivery / admitted service use
- Scoped observations and corrections One eligible event per earned unit
- VOUCH / earned obligations
- Finite payees, amounts and receipts Original payout operations
- Review targets the implicated service; support, evidence and money retain their own states.

| Event | Preserve and recover |
| --- | --- |
| Provider evidence is contested | Fence the implicated service or payout under policy, arrange a funded alternative where needed, preserve recipient eligibility and the evidence needed for review. |
| Payment provider times out | Keep the earned liability and original operation. Reconcile before replacement payment; do not bill another care event for the same delivery. |
| Recipient loses a key or disagrees | Use assisted recovery or independent appeal. A credential is an access tool, and a provider cannot cancel eligibility by controlling it. |

No global atomicity is implied. Local state changes and outbox actions commit within their authority; external legal, care and monetary effects retain their declared evidence and recovery bounds.

[← Appendix W — Voluntary migration contracts](appendix-w-voluntary-migration-contracts.md) · [Contents](README.md) · [Appendix Y — Care eligibility and continuity contracts →](appendix-y-care-eligibility-and-continuity-contracts.md)
