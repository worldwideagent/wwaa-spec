# Appendix AB — Border contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AA — Enclave policy contracts](appendix-aa-enclave-policy-contracts.md) · [Contents](README.md) · [Appendix AC — Portable execution contracts →](appendix-ac-portable-execution-contracts.md)

<a id="page-596"></a>

## Appendix AB.1 / intent, reservation and admission

<sub>[PDF page 596](wwaa-master-specification-v5.6.1.pdf#page=618) · section key `border_records`</sub>

**Proposed v5.6.1 application** · [233a / Bound evidence, budgets and price](16-pricing-and-abuse-controls.md#page-233a)

Earlier immutable terms feed later decisions; mutable remaining balances stay outside signed contract digests.

**SCHEMATIC CONTRACT / PIN COMPLETE TYPES AND CANONICALIZATION**

```
border_intent = {
  profile: "WWAP-BORDER/1.0", intent_id, original_operation_id,
  authority_id, enclave_id, responsible_principal_id,
  service_ref, unit_scope_digest, proposed_terms_digest,
  quote_digest, grants_snapshot_digest, dependency_scope_digest,
  usage_policy_digest, royalty_policy_digest,
  responsibility_digest, required_reservations_digest,
  disclosure_policy_digest, status_requirement_digest,
  enclave_policy_digest  # optional declared context, no external override
}
# intent_digest excludes signatures/self, mutable balances and later hashes.
border_admission = {
  border_admission_id, border_intent_digest, admitted_scope_digest,
  reservation_acknowledgements, status_evidence_digest,
  decision_authority_id, accepted_fence, permitted_window,
  supported_profiles_digest
}
# Admission precedes the final accepted service record and future use/receipt.
```

| Record | Required binding |
| --- | --- |
| Required reservations | Earlier typed requirements for money, operational capacity and liability cover: owner, asset/unit, finite maximum, source allowance, scope and release terms. Separate incompatible assets and resources. |
| Reservation acknowledgement | Owner's immutable reservation_id/digest, border_intent_digest, type, exact amount/scope, grant/terms, fence and recovery conditions. No later border admission or service result hash. |
| Reservation state | Remaining and active allocated amount, current fence, original operation, pending effects and release/claim state. Updates do not rewrite the acknowledged contract. |
| Accepted service / use binding | Service owner references prior border_admission_id/digest and exact accepted terms. Later admitted utilization refers to that contract and the original eligible unit. |
| Obligation / disposition | VOUCH allocation or remedy references prior contract/use, accepted policies, payees, finite source reservations and decision authority. External rail effects retain original keys. |

Hash order: intent and prior policies → owner reservations → border admission → accepted service → observed/admitted use → allocation/receipt. A separate acceptance document may acknowledge the earlier immutable offer; do not insert the later acceptance hash into that offer. Canonical signatures, domain separation and scoped authority follow the shared master contract. Changing a requirement creates a new version and reconciles old reservations before reuse. PER readiness references prior due epochs only; current work evidence follows its actual execution, without a circular prerequisite.

<a id="page-597"></a>

## Appendix AB.2 / admission recovery and fixtures

<sub>[PDF page 597](wwaa-master-specification-v5.6.1.pdf#page=619) · section key `border_atomicity`</sub>

The sketch separates each owner's local commit from remote acknowledgements and external effects.

**LOCAL COMMITS / NO CROSS-OWNER ATOMICITY CLAIM**

```
# Gateway authority: durable intent before remote work.
BEGIN
  op = claim_original_operation(scope, key, request_digest)
  replay_or_reject_digest_conflict(op)
  intent = pin_terms_rights_scope_and_required_reservations()
  append_outbox("RESERVE", original_owner_keys, intent.digest)
  persist_phase(op, "RESERVING")
COMMIT
# Each owner atomically claims its key, fences and reserves actual capacity.
# UNKNOWN: reconcile that same owner operation; retain pending encumbrances.
BEGIN  # admission authority, after durable owner acknowledgements
  lock_intent_and_fence(); verify_all_acks_and_required_current_status()
  admission = append_immutable_admission(intent, exact_acknowledgements)
  append_outbox("ACCEPT_SERVICE", original_service_key, admission.digest)
  persist_phase(op, "ADMITTED")
COMMIT
# Service owner separately accepts, executes and admits the eligible unit.
# VOUCH separately consumes its named reservations once and books payables.
# Payout worker uses the original rail key; timeout remains PAYMENT_UNKNOWN.
```

| Fixture | Required result |
| --- | --- |
| BDR-T01 / policy laundering | 95% local retention or zero carrying cannot change the accepted external fee, grant or protected payable. Internal use of imported material still observes its applicable duty. |
| BDR-T02 / concurrent gateways | Two USD 220 intents race for USD 300; only one obtains coverage. A copied acknowledgement cannot fund another intent or double-pledge the same bond. |
| BDR-T03 / retry and uncertainty | Lost reservation, admission or payout response retains original keys/digests and holds; changed payload conflicts. TTL and worker replacement cannot release or repeat an unresolved effect. |
| BDR-T04 / privacy and proof | Required private evidence is authorized or admission fails. A public hash, score or signature cannot substitute for missing rights, current status or complete-use evidence. |
| BDR-T05 / correlated claims | Multiple claimants share remaining pledge limits; review rejects unsupported affiliate seizure. Preserve wages, customer money, HCE funds and reserve backing. |
| BDR-T06 / version and hash order | Old accepted terms survive a policy change. Reject self/future hash cycles, stale-fence acceptance and unsupported profile downgrades. |
| BDR-T07 / disconnected and partial | Offline scope and allowances remain bounded. Partial delivery, source withdrawal and delayed success preserve separate use, liability, rights and settlement states. |

Fixtures require canonical input/output records, state transitions, journal deltas and restart traces under the actual selected owners. The pseudocode does not establish a distributed implementation or proof of physical delivery. Validate the affected state and reserves again before every authorized dispatch.

[← Appendix AA — Enclave policy contracts](appendix-aa-enclave-policy-contracts.md) · [Contents](README.md) · [Appendix AC — Portable execution contracts →](appendix-ac-portable-execution-contracts.md)
