# Appendix AQ — Fork conservation contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AP — Attestation integration](appendix-ap-attestation-integration.md) · [Contents](README.md) · [Appendix AR — Inter-branch exchange →](appendix-ar-inter-branch-exchange.md)

<a id="page-624"></a>

## Appendix AQ.1 / domains and ancestor allocation

<sub>[PDF page 624](wwaa-master-specification-v5.6.1.pdf#page=646) · section key `fork_allocation_records`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](34-fork-conservation-and-inter-branch-continuity.md#page-438a)

Prior policies precede descriptors; certified allocation follows the actual owner's durable decision. No record hashes its future acknowledgement.

**PROPOSED RECORD SKETCH / ACYCLIC REFERENCES**

```
branch_descriptor = {genesis_id, parent_branch_id, fork_checkpoint,
  fork_event_id, descriptor_nonce, rule_profile_digest,
  creation_authority_policy_digest, encoding_and_hash_profile}
branch_id = H(branch_label || canonical(branch_descriptor))
execution_domain = {domain_version, genesis_id, branch_id, fork_event_id}
execution_domain_digest = H(domain_label || canonical(execution_domain))
# Fixed labels and the hash/encoding profile are pinned.
# A later signed acceptance references this branch_id.
fork_manifest = {fork_event_id, ancestor_checkpoint,
  ancestor_authority_and_finality_policy, branch_descriptors,
  asset_registry_digest, entitlement_root, encumbrance_root,
  migration_policy_digest, allocator_authority_and_fence,
  physical_handover_plan_digest, continuity_allocation_plan_digest}
signature_context = {profile: "WWAA-SIG-v2", schema_version,
  execution_domain_digest, epoch_reference, tx_scope,
  authority_id, audience, algorithm_profile}
signed_action = {signature_context, canonical_payload_digest,
  original_operation_id, nonce_or_sequence, valid_window, fence}
allocation_intent = {original_operation_id, fork_manifest_digest,
  ancestor_entitlement_id, asset_id, exponent, amount_units,
  destination_domain_digest, destination_beneficiary,
  holder_or_delegate_authority, migration_policy_digest}
ancestor_allocation_certificate = {allocation_intent_digest,
  original_operation_id, source_domain_digest, source_authority_id,
  ancestor_checkpoint, ancestor_entitlement_id,
  asset_id, exponent, amount_units, destination_domain_digest,
  destination_beneficiary, allocation_sequence, source_fence,
  migration_policy_digest, finality_evidence_binding}
destination_activation_receipt = {original_operation_id,
  ancestor_allocation_certificate_digest, ibc_packet_receipt_digest,
  destination_authority_id, credited_asset_and_amount,
  destination_journal_operation_id, status_and_fence}
claim_and_spend_operation = {original_intent_digest,
  allocation_operation_id, activation_operation_id,
  payment_operation_id, exact_quote_and_terms, state, unresolved_effects}
```

**ALLOCATION OUTLINE / EACH OWNER COMMITS ITS OWN BOOK**

```
BEGIN  # one qualified ancestor allocation authority
  claim_idempotency(original_operation_id, intent_digest)
  lock_entitlement_and_policy_caps(); verify_authority_and_scope()
  require(0 < amount_units <= available_unallocated_units)
  commit_disposition_once(); append_certificate_and_outbox()
COMMIT
# Certificate consumption and destination credit commit together there.
# UNKNOWN remains encumbered; no new ID or timeout-based reallocation.
```

IBC owns source-checkpoint verification, packet transport and its inbox. FRK adds certificate-level single consumption across channels. VOUCH owns the actual asset disposition and credit; physical and care plans keep their separate authorities. Digest fields exclude their own signatures and all future receipts.

<a id="page-625"></a>

## Appendix AQ.2 / fork conservation acceptance fixtures

<sub>[PDF page 625](wwaa-master-specification-v5.6.1.pdf#page=647) · section key `fork_conservation_fixtures`</sub>

Implementation release scenarios; document arithmetic is not a deployed-protocol correctness proof.

| Fixture | Required outcome |
| --- | --- |
| FRK-T01 / wrong context | Replay an A mandate on B or as another tx_scope. Reject the effect using authenticated expected domain/purpose; preserve original historical verification. FRK-005–008. |
| FRK-T02 / ambiguous encoding | Vary field boundaries, algorithm aliases, integer formats or descriptor nonce. Independent implementations agree on canonical bytes or reject; no branch-ID collision by construction ambiguity. FRK-005,009. |
| FRK-T03 / incomplete snapshot | Omit a pending withdrawal, shared bond or creator payable. Do not treat the inclusion-proved leaf as entirely free. Reconcile the declared inventory. FRK-010–014. |
| FRK-T04 / isolated doubleclaim | A and B each request 100 against one 100-unit entitlement while disconnected. At most one qualified disposition finalizes; peer nullifier exchange cannot justify both. FRK-015–019. |
| FRK-T05 / invented slices | Change slice_index, keys, relayers or operation aliases to exceed the entitlement. Enforce one authoritative budget, body binding and aggregate limits. FRK-016–017. |
| FRK-T06 / nested fork | Allocate 70/30, then fork the 70-unit recipient. Descendant grants stay within rights transferred out of 70; they cannot reactivate the original 100. FRK-017–018. |
| FRK-T07 / lost source reply | Commit allocation then drop the response. Retry recovers the same certificate; source availability does not increase and no second allocation is minted. FRK-020,022. |
| FRK-T08 / duplicate activation | Relay one certificate over two channels or aliases. Certificate-level consumption and credit commit once, independently of packet-level deduplication. FRK-021. |
| FRK-T09 / destination unknown | Lose activation/payment acknowledgement and request redirect. Retain the original state until confirmed non-use/fenced cancellation or return; a timeout cannot release principal. FRK-022–024. |
| FRK-T10 / anchor takeover | A dispatcher changes branch, beneficiary or disclosure scope outside its mandate. Reject the unauthorized action while preserving recipient support and recovery. FRK-025. |
| FRK-T11 / late passive claim | Expire the illustrated service window or change epoch cadence. Preserve underlying entitlement and protected care; expose actual retention, funding and recovery limits. FRK-026–027. |
| FRK-T12 / protected liabilities | Migrate a prepared escrow, warranty claim or care earmark. Preserve owner, beneficiary, original operation and restrictions; no double pledge, forced conversion or claim deletion. FRK-004,012–014,028. |

Record canonical preimages, accepted authorities, original-operation journals and per-asset recovery states. These proposed implementation gates are not evidence of deployed correctness or universal adoption.

[← Appendix AP — Attestation integration](appendix-ap-attestation-integration.md) · [Contents](README.md) · [Appendix AR — Inter-branch exchange →](appendix-ar-inter-branch-exchange.md)
