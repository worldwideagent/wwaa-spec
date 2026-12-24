# Appendix AJ — Archive and partition contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AI — Client authority and portable state](appendix-ai-client-authority-and-portable-state.md) · [Contents](README.md) · [Appendix AK — Completion and dispute contracts →](appendix-ak-completion-and-dispute-contracts.md)

<a id="page-612"></a>

## Appendix AJ.1 / archive admission and recovery records

<sub>[PDF page 612](wwaa-master-specification-v5.6.1.pdf#page=634) · section key `streets_archive_records`</sub>

**Proposed v5.6.1 application** · [391a / Keep authority current across a handoff](32-continuous-mesh-and-streets.md#page-391a)

The readiness object authenticates earlier custody and resource evidence; it cannot fund its own prerequisites.

**SCHEMA / ACYCLIC SETUP AND OWNER-SCOPED OUTBOX**

```
archive_manifest = {object_id, revision, ciphertext_digest, bytes,
  encoding_profile, k, n, fragment_manifest_digest,
  source_rights_digest, key_recovery_policy_digest, retention_until}
archive_intent = {profile: "WWAP-ARCHIVE/1.0", operation_id,
  manifest_digest, terms_digest, placement_policy_digest, m,
  setup_limit, retention_limit, repair_limit, coverage_terms_digest}
custody_ack = {intent_digest, manifest_digest, custodian_authority,
  assigned_fragment_ids, byte_commitments, capacity_reservation,
  retention_scope, original_operation_id, fence, signature}
retrieval_observation = {manifest_digest, custody_ack_digest,
  challenge_id, proof_profile, nonce, deadline_policy,
  response_digest, result, restore_key_test_digest, as_of}
archive_readiness = {intent_digest, funding_ack_digests,
  capacity_ack_digests, custody_ack_digests, check_digests,
  accepted_failure_model_digest, authority_id, fence, expires_at}
# Each immutable digest excludes itself, signatures and future events.
# Signed grants restrict plaintext, ciphertext and recovery separately.
BEGIN  # each actual owner, original operation and canonical request
  reserve_setup_or_capacity_once(intent_digest); append_outbox()
COMMIT
# Provision -> custody ACK -> challenge/restore; retain UNKNOWN.
BEGIN  # service authority after the required durable owner ACKs
  verify_coverage_checks_rights_and_fences(); record_readiness_once()
  append_service_accept_outbox(original_service_key)
COMMIT
# Repair gets its own bounded intent/owner holds, never a blank cheque.
```

| Fixture | Required result |
| --- | --- |
| RES-T01 / count is not coverage | For k=3,n=5, three custody signatures cover only fragments 1 and 2. Reject readiness. Test correlated/shared storage and missing key recovery separately. RES-001-003. |
| RES-T02 / setup cycle or race | Try to require active service before paying setup, or reuse one capacity hold across two intents. Reject; owner setup holds precede readiness and remain exclusive. RES-004-006. |
| RES-T03 / outage and lost ACK | Lose a custody response, delay a challenge or replay its nonce. Keep original operations and UNKNOWN; no immediate fraud verdict, duplicate fee or released uncertain hold. RES-002,007,008. |
| RES-T04 / restore and repair | Remove a failure domain, rotate/lose keys or exhaust repair funds. Reconstruct/decrypt only under actual permissions/resources; record unavailable bytes and bounded remedies. RES-003,008,009. |

archive_intent.terms_digest binds the canonical governing terms identified by term_cid under its pinned hash/profile; retain distinct license and quote bindings. Pin exact encodings, proof suite, fragment units and retention rules. A PoR vector alone does not qualify correlated availability or operational restoration.

<a id="page-613"></a>

## Appendix AJ.2 / exclusive offline allocations

<sub>[PDF page 613](wwaa-master-specification-v5.6.1.pdf#page=635) · section key `streets_partition_records`</sub>

**Proposed v5.6.1 application** · [558a / Decide whether a claim can ship](appendix-p-implementation-audit.md#page-558a)

The parent reserves first; the certificate delegates that resource, while local effects and later reconciliation retain separate finality.

**CERTIFICATE AND JOURNAL / NO SIGNATURE-ONLY DOUBLE-SPEND CLAIM**

```
offline_allocation_certificate = {profile: "WWAP-PARTITION/1.0",
  certificate_id, issuer_authority, parent_reservation_digest,
  branch_certificate_digest, delegate_key_binding, parent_fence,
  asset_or_resource_id, unit_profile, ceiling_or_slot_ids,
  recipient_scope, allowed_operations, delegation_depth,
  valid_window, clock_policy_digest, enforcement_model_digest,
  finality_mode, conflict_remedy_policy_digest, signature}
offline_effect = {certificate_digest, original_operation_id,
  request_digest, local_writer_epoch, monotonic_sequence,
  predecessor_digest, recipient_binding, quantity, terms_digest}
BEGIN  # qualified local authority, not arbitrary copied wallet state
  claim_original_operation_and_digest(); validate_certificate_scope()
  enforce_durable_fence_and_remaining_exclusive_slice()
  consume_local_slice(); append_effect_and_outbox_once()
COMMIT
# A prior allocation intent precedes parent reservation and certificate.
# Receiver deduplication is local, not a check of all disconnected use.
BEGIN  # reconnect at the actual parent owner
  authenticate_branch_and_journal(); deduplicate_original_effects()
  reconcile_spent_unknown_unused_and_conflicting_claims()
  append_decision(); release_only_confirmed_unused_rights()
COMMIT
# Source statements remain evidence; each memory authority admits them.
```

| Fixture | Required result |
| --- | --- |
| RES-T05 / cloned ceiling | Replay cloned A=USD60 against two isolated payees while B=USD40 shares a USD100 parent. Detect/contain conflict under the declared model; never claim all USD160 is funded. RES-010-013. |
| RES-T06 / expiry and restart | Expire a certificate or restore an earlier local image while effects are unknown. Do not reset capacity or reissue unused-looking funds; preserve original identities. RES-011,014. |
| RES-T07 / semantic merge | Merge contradictory signed observations, duplicate receipts and out-of-scope/private branches. Preserve permitted evidence; reject unauthorized use and auto-promotion. RES-015. |
| RES-T08 / capacity and damages | Conflicting resource windows have uncertain clocks and USD400 awards against USD300 cover. Do not infer global priority; retain USD100 unpaid and all affected duties. RES-016-018. |

No global writer, hardware vendor or biological identity is mandated. The accepted enforcement model must substantiate its assurance. Where it cannot prevent cloned consumption, use bounded conditional acceptance or require coordination; a local counter is not sufficient by assertion.

[← Appendix AI — Client authority and portable state](appendix-ai-client-authority-and-portable-state.md) · [Contents](README.md) · [Appendix AK — Completion and dispute contracts →](appendix-ak-completion-and-dispute-contracts.md)
