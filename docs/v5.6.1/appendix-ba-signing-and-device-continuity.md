# Appendix BA — Signing and device continuity

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AZ — Confidential channel contracts](appendix-az-confidential-channel-contracts.md) · [Contents](README.md) · [Appendix BB — Integrated resilience →](appendix-bb-integrated-resilience.md)

<a id="page-643"></a>

## Appendix BA / signing and enrollment record sketches

<sub>[PDF page 643](wwaa-master-specification-v5.6.1.pdf#page=665) · section key `v54_signing_records`</sub>

**Proposed v5.6.1 application** · [475a / What assurance survives composition?](37-mathematical-models-and-verification.md#page-475a)

Illustrative fields make ownership and migration visible. Canonical schemas and complete cryptographic vectors remain implementation gates.

**RECORD SKETCH / NO SEEDS OR SECRET MATERIAL IN THE JOURNAL**

```
SigningDelegation {
  issuer_account, issuer_policy_epoch, delegation_id, child_key_digest,
  child_suite_id, purpose, audience, tenant, role_scope,
  not_before, not_after, usage_limit, status_policy, root_signature
}
StatefulSigningLease {
  service_id, signer_incarnation, tree_id, algorithm_parameter_ids,
  allocation_owner, disjoint_leaf_domain, lease_epoch, status_ref,
  parent_delegation_digest, anti_rollback_profile
}
LeafUseRecord {
  tree_id, leaf_index, signer_incarnation, original_operation,
  payload_digest, state: RESERVED | USED | BURNED | UNKNOWN,
  durable_reservation_ref, exact_result_digest_or_unresolved_ref
}
DeviceEnrollment {
  device_key_digest, enrollment_id, owner_policy_epoch, challenge,
  evidence_digest, vendor_suite_chain, measurement_and_tcb_version,
  independent_checks, accepted_assurance, verification_time,
  status_and_reenrollment_policy, operational_credential_digest
}
```

A signature is released only after the corresponding reserved state has crossed its qualified durability/ownership boundary. Repeating the same original operation returns the exact recorded result where permitted; uncertainty cannot authorize signing a different payload with that leaf. Leaf exhaustion creates a new authorized tree or a visible refusal.

A signer incarnation is not merely a timestamp or caller-chosen UUID. Its meaning comes from the accepted lease/epoch authority and anti-rollback enforcement. Device enrollment is likewise a scoped verification event, distinct from later device health, observation truth and service authority.

All records inherit canonical suite/context encoding, bounded lengths, disclosure policy, freshness and original-operation rules. Raw device identifiers and telemetry remain private where required; public provenance can reference an admitted commitment without granting access to its bytes.

<a id="page-644"></a>

## Appendix BA / signing and device acceptance fixtures

<sub>[PDF page 644](wwaa-master-specification-v5.6.1.pdf#page=666) · section key `v54_signing_fixtures`</sub>

Exercise the proposed target with real signer state, current owner policy and the full envelope.

| Fixture | Required outcome |
| --- | --- |
| SIG-T01 / cloned ephemeral tree | Fork or restore a process with identical one-time material and counter. The profile prevents duplicate ownership or refuses signing; a short expiry is not accepted as the mitigation. |
| SIG-T02 / crash after leaf allocation | Lose the response after durable reservation/signature release, then retry with the original and a changed payload. Preserve the original result or UNKNOWN; never reuse the leaf for the changed payload. |
| SIG-T03 / restored random state | Restart two instances with the same saved RNG/seed and cached root certificate. New tree admission requires qualified independent entropy, incarnation and ownership evidence; no automatic fresh-root assumption. |
| SIG-T04 / suite downgrade | Remove ML-DSA from a required AND envelope or label a lower-category parameter set as 256s. Reject before effect. Pure SLH requires the independently accepted successor policy. |
| SIG-T05 / delegation or channel overreach | Use a valid child key or MAC for another tenant, audience, purpose, expired scope or new spend authority. Reject the excess permission and retain the original operation state. |
| SIG-T06 / enrollment laundering | Wrap stale/forged vendor enrollment evidence in a valid SLH signature. Preserve the weaker origin and reject unsupported device assurance; the new wrapper cannot repair enrollment truth. |
| SIG-T07 / telemetry confusion | A verifier holding a shared MAC key fabricates a device observation, or an enrolled device changes firmware. Do not treat the tag as independent authorship; apply required corroboration and lifecycle gates. |
| SIG-T08 / unresolved cutover | Rotate suite while a service/payment outcome is UNKNOWN. Advance only the authorized epoch; keep old bytes, holds, warranties, royalties and care duties until their actual owners reconcile. |

Record exact profile, artifact digest, policy epoch, expected owner transitions, observed error and durable outcome for each run. These are proposed acceptance fixtures, not results of a deployed signer or hardware-attestation test.

[← Appendix AZ — Confidential channel contracts](appendix-az-confidential-channel-contracts.md) · [Contents](README.md) · [Appendix BB — Integrated resilience →](appendix-bb-integrated-resilience.md)
