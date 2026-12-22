# Appendix AS — Physical and care continuity

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AR — Inter-branch exchange](appendix-ar-inter-branch-exchange.md) · [Contents](README.md) · [Appendix AT — Fork integration →](appendix-at-fork-integration.md)

<a id="page-628"></a>

## Appendix AS.1 / physical and care transition records

<sub>[PDF page 628](wwaa-master-specification-v5.6.1.pdf#page=650) · section key `fork_continuity_records`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](34-fork-conservation-and-inter-branch-continuity.md#page-438a)

Existing owners sign their own decisions. The fork manifest references prior plans; later receipts assemble acknowledgements without cyclic digests.

**RECORD SKETCH / NO GLOBAL PROPERTY OR PERSON REGISTRY**

```
resource_claim = {resource_claim_id, canonical_asset_id,
  right_scope_digest, geometry_and_unit_profile_digest, authority_id,
  execution_domain_digest, installation_or_custody_epoch, fence,
  capacity_and_existing_allocation_digest, source_status_digest,
  evidence_basis_digest, permitted_mirror_scope}
handover_intent = {original_operation_id, fork_checkpoint_id,
  source_domain_digest, destination_domain_digest,
  resource_claim_digest,
  required_consent_digest, inherited_obligation_digest,
  target_scope_and_fence, transition_policy_digest, expires_at}
handover_receipt = {handover_intent_digest, original_operation_id,
  source_decision_ack_digest, destination_activation_ack_digest,
  external_handover_evidence_digest, unresolved_effects, status}
continuity_allocation_plan = {plan_id, fork_checkpoint_id,
  program_id, policy_digest, authorized_cohort_commitment,
  model_snapshot_digest, valuation_date, service_horizon,
  alpha_beta_definition_digest, asset_liability_partition_digest,
  protected_claims_digest, funding_and_bridge_plan_digest,
  consent_and_review_bindings, required_authority_set}
continuity_settlement_receipt = {original_operation_id,
  continuity_allocation_plan_digest, obligation_id,
  source_reservation_ack_digest, asset_id, exponent, amount_units,
  source_domain_digest, destination_domain_digest,
  destination_funding_ack_digest,
  provider_operation_ids, outcome, unresolved_remainder}
# Prior plans/intents exclude their own digest and future ACKs.
# Each owner ACK binds the prior intent, original operation and scope.
# The assembled receipt references existing ACKs after they are issued.
```

Domain digests reference FORK-GUARD execution_domain objects under their pinned canonical encoding. The existing FORK-GUARD manifest may bind physical_handover_plan_digest and continuity_allocation_plan_digest. The physical plan enumerates required handover intents and actual rights/owners. A plan, imported snapshot or source ACK cannot alone authorize destination activation or count a transfer as settled.

COMMERCE/LOGISTICS own admitted physical service and custody transitions; CARE/ELIGIBILITY own their scoped support decisions; SPINE retains evidence; RIGHTS governs grants; VOUCH owns actual resources and posting. IBC authenticates the declared message/evidence path and supplies no missing authority. Preserve typed units, audiences, privacy and original-operation recovery.

<a id="page-629"></a>

## Appendix AS.2 / physical and care continuity fixtures

<sub>[PDF page 629](wwaa-master-specification-v5.6.1.pdf#page=651) · section key `fork_continuity_fixtures`</sub>

These scenarios qualify the implementation and selected authority model; document arithmetic is not a passed physical or actuarial guarantee.

| Fixture | Required result |
| --- | --- |
| RLK-T01 / spatial aliases | Register overlapping geometry under different H3 resolutions, IDs or vertical rights. Detect actual conflicting right scope without rejecting legitimate distinct rights or inventing title. RLK-001–004. |
| RLK-T02 / duplicated liveness | Both branches replay the same custodian/sensor/auditor statements. Only the accepted current authority/fence may issue the exclusive allocation; evidence copies add no capacity. RLK-005–008. |
| RLK-T03 / partitioned handover | Drop source or destination ACK after a durable transition. Preserve original intent, fence and UNKNOWN; neither side reactivates conflicting rights on a local timeout. RLK-007–010. |
| RLK-T04 / telemetry loss | Lose one input of a selected 3-of-3 rule. Apply its scoped uncertainty/inspection policy; no automatic seizure, global service freeze or support cancellation. RLK-004,011–012. |
| RLK-T05 / capacity and warranty | Transfer a 100 m³ allocation with 60 m³ already committed and an unresolved installation claim. At most 40 m³ remains unallocated; preserve the old warranty/payable under actual terms. RLK-006,009–010. |
| RLK-T06 / double care backing | Put the same restricted reserve in parent and child plans or in free ancestor principal. Reject duplicate backing; preserve current per-order funding and accountable duties. RLK-013–014. |
| RLK-T07 / coerced anchor | A dispatcher changes a recipient's branch or fund custody without authority. Reject the action; retain support, assisted choice, privacy, appeal and the funded transfer/shortfall path. RLK-015–016. |
| RLK-T08 / formula mismatch | Compute the 60%/20%/10,000,000 case as 4,000,000 units; flag unequal care intensity and uncertain cluster data. Zero adjustment cannot erase actual residual obligations. RLK-017–020. |
| RLK-T09 / stream collapse | Replace the 4,000,000 deposit with contingent 40% receipts, then lower the base to 100,000/year. Expose the 40,000 flow and 560,000 modeled gap; no solvency assertion from the rule alone. RLK-021–022. |
| RLK-T10 / bridge exit and retry | Lose an endowment transfer acknowledgement or stop branch participation. No duplicate payout or timeout release; preserve actual claims, funded care and scoped new-risk controls. RLK-023–024. |

Retain authority/fence history, exact units/assets, signed plans and consents, source/destination ACKs, claim/reserve journals, scenario assumptions and unresolved effects. Test human access and funded service handover separately from message verification.

[← Appendix AR — Inter-branch exchange](appendix-ar-inter-branch-exchange.md) · [Contents](README.md) · [Appendix AT — Fork integration →](appendix-at-fork-integration.md)
