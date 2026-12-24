# Appendix AR — Inter-branch exchange

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AQ — Fork conservation contracts](appendix-aq-fork-conservation-contracts.md) · [Contents](README.md) · [Appendix AS — Physical and care continuity →](appendix-as-physical-and-care-continuity.md)

<a id="page-626"></a>

## Appendix AR.1 / clients, packets and foreign dependencies

<sub>[PDF page 626](wwaa-master-specification-v5.6.1.pdf#page=648) · section key `fork_ibc_records`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](34-fork-conservation-and-inter-branch-continuity.md#page-438a)

Fields are an implementation sketch. Canonical source/destination domains use FORK-GUARD; each owner signs only its actual decision.

**RECORD SKETCH / CANONICALIZE AND VERSION BEFORE IMPLEMENTATION**

```
ibc_client = {client_id, source_domain_digest, source_authority_id,
  client_profile_digest, trusted_checkpoint_digest, latest_height,
  finality_policy_digest, rule_set_digest, verifier_digest,
  key_or_validator_history_digest, freshness_policy, state, recovery_policy}
ibc_packet = {source_domain_digest, destination_domain_digest,
  source_authority_id, destination_service_id, channel_id, channel_epoch,
  sequence, original_operation_id, application_profile_digest,
  payload_kind, payload_digest, deadline_policy_digest}
ibc_proof_envelope = {packet_digest, source_checkpoint_digest,
  client_update_evidence, inclusion_proof}
ibc_receive_record = {packet_identity, packet_digest, original_operation_id,
  validated_client_checkpoint, application_state,
  local_effect_or_dispatch_digest, application_ack_digest_or_pending}
royalty_payload = {original_operation_id, utilization_event_id,
  source_obligation_id, source_slice_version, bom_revision_digest,
  royalty_policy_digest, term_cid, beneficiary_binding,
  asset_id, exponent, amount_units, source_reservation_ack_digest,
  destination_domain_digest}
ibc_outbox_record = {packet_digest, payload_digest, sequence, dispatch_state}
ForeignBOMStub = {origin_domain_digest, origin_object_id, origin_revision,
  source_checkpoint_digest, upstream_bom_root, inclusion_evidence,
  rights_grant_digest, usage_policy_digest, royalty_policy_digest,
  status_policy_digest, availability_binding, import_mapping_digest}
# Prior payload -> packet -> checkpoint -> proof envelope -> later ACK.
# A committed packet excludes its later inclusion proof/checkpoint and ACKs.
# Source ACKs bind prior intents; assembled receipts reference ACKs later.
```

source_domain_digest and destination_domain_digest reference FORK-GUARD execution_domain objects. An ANCESTOR_ALLOCATION payload binds its certificate and exact beneficiary/asset; destination_activation_receipt records the actual destination journal result. REALITY-LOCK and HCE payloads reference their own prior intents and owner acknowledgements. A transport receipt alone creates neither principal nor custody.

Transport uniqueness uses the authenticated source domain/authority and channel ID/epoch/sequence; application idempotency additionally binds original_operation_id and the consumed certificate/obligation slice. Byte-identical retry returns the existing outcome. Changed bytes conflict. Unknown critical fields fail before admission.

<a id="page-627"></a>

## Appendix AR.2 / decisive inter-branch fixtures

<sub>[PDF page 627](wwaa-master-specification-v5.6.1.pdf#page=649) · section key `fork_ibc_fixtures`</sub>

The scenarios qualify future implementations. Document review and illustrative arithmetic are not passing bridge or proof-system tests.

| Fixture | Required result |
| --- | --- |
| IBC-T01 / wrong client | A valid root from a different genesis, authority or branch fails the expected client/domain binding. No effect or root advancement follows. IBC-001–002. |
| IBC-T02 / expired or forked history | Competing roots, expired trust and unrecognized key/rule updates enter the declared scoped recovery path. Do not reset old obligations or replay state. IBC-003–004. |
| IBC-T03 / incomplete validity proof | A proof omits an input, uses old verifier rules or proves only one leaf. Reject claims exceeding its pinned relation or accepted checkpoint. IBC-005–006. |
| IBC-T04 / unavailable truth or bytes | A valid transition consumes false telemetry or unavailable ciphertext. Preserve evidence/availability uncertainty; do not claim physical truth or future solvency. IBC-007–008. |
| IBC-T05 / replay and alias | Replay one packet through two relays/channels or substitute its beneficiary. Exactly one authorized application effect may consume the bound entitlement. IBC-009–010. |
| IBC-T06 / lost acknowledgement | The destination executed but its ACK is lost. A source timeout cannot refund and resend as a new operation without qualified non-execution/remedy evidence. IBC-011–012. |
| IBC-T07 / unbacked royalty credit | An outbox leaf is authentic but source funds or destination settlement are missing. Preserve the payable/pending state; mint no native destination proceeds. IBC-013–016. |
| IBC-T08 / stale foreign stub | Registration membership exists but the required grant, scarce seat, status or bytes are unavailable. No implicit license, fresh validity or duplicate capacity follows. IBC-017–020. |
| IBC-T09 / two clearing pools | The same royalty slice enters CLEAR, bridge netting and direct payout concurrently. The shared owner permits only the accepted reservation/decision path. IBC-021–022. |
| IBC-T10 / unequal instruments | 100 KNC-B against 60 KNC-A is not a 40-token net payable. Enforce typed funded FX, limits, slippage and UNKNOWN recovery. IBC-023–024. |
| IBC-T11 / history privilege | A valid PER imported on another branch does not create validator weight, independent evidence, credit or signing authority. Retain original claim/status scope. IBC-025. |
| IBC-T12 / fake global revocation | An alleged genesis authority orders a global tombstone or peer ban. Reject absent actual scope; retain replay gaps, claims, care and scoped recovery. IBC-026–028. |

Retain source client/rule versions, packet preimages, ledger/claim reservations, acknowledgements, actual asset identities and expected recovery states. Include unavailable relayers, conflicting finality evidence, partial payouts and finite recovery costs.

[← Appendix AQ — Fork conservation contracts](appendix-aq-fork-conservation-contracts.md) · [Contents](README.md) · [Appendix AS — Physical and care continuity →](appendix-as-physical-and-care-continuity.md)
