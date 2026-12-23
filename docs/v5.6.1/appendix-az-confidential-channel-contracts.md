# Appendix AZ — Confidential channel contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AY — Cryptanalytic evidence and response](appendix-ay-cryptanalytic-evidence-and-response.md) · [Contents](README.md) · [Appendix BA — Signing and device continuity →](appendix-ba-signing-and-device-continuity.md)

<a id="page-641"></a>

## Appendix AZ / explicit channel and object records

<sub>[PDF page 641](wwaa-master-specification-v5.6.1.pdf#page=663) · section key `v54_channel_records`</sub>

**Proposed v5.6.1 application** · [475a / What assurance survives composition?](37-mathematical-models-and-verification.md#page-475a)

Illustrative typed boundaries. Exact encodings, algorithms and state owners must be qualified before interoperability.

**REFERENCE SHAPES / NEVER STORE RAW SECRETS IN A PUBLIC MANIFEST**

```
ChannelProfile {
  profile_id, version, crypto_policy_digest, scope
  secret_source_kind # exactly KEM or PSK
  KEM {kem_suite, kem_revision, parameter_set, variant}
  PSK {psk_scope_ref, provisioning_policy_ref, psk_epoch}
  key_reuse_rule, maximum_key_epoch, erasure_policy
  signature_suite, transcript_schema, kdf_or_combiner
  key_confirmation, record_protection, nonce_rule
  client_runtime_trust, transport_assurance_label
}
PeerKeyBinding { # KEM branch only
  peer_anchor, branch_id, key_role, policy_epoch
  kem_key_digest, key_uri, exact_length, expires_at
  issuer_authority, authenticated_binding, status_ref
}
SessionAdmission {
  profile_digest, offered_suites_digest, selected_suite
  peers_and_roles, secret_binding_digest, transcript_digest
  session_id, incarnation, confirmations, owner_receipt
  permissions, created_at, expires_at, recovery_cursor
}
ProtectedObject {
  tenant_id, recipient_scope, object_type, original_operation
  content_version, channel_profile_digest, key_epoch
  aad_schema, sequence_or_nonce, ciphertext, tag
  exposure_history_ref, archival_wrapper_inventory_ref
}
```

The discriminator selects exactly one branch; omit the other branch and its fields. KEM admission binds the authenticated PeerKeyBinding; PSK admission binds its non-secret scope, provisioning-policy reference and epoch. Secret-binding digests authenticate those references, never raw PSK bytes. Actual secrets remain in scoped custody; reference disclosure follows the accepted privacy policy.

An append-only local journal records OFFERED, AUTHENTICATED, CONFIRMED, ACTIVE, DRAINING and CLOSED transitions with their owners and failure reasons. AUTHENTICATED is not ACTIVE; key confirmation is not service completion. Expired keys cannot admit a fresh session, while historical verification and unresolved operation reconciliation retain their original context.

Key bytes and ciphertexts have exact suite-specific lengths. Secret material belongs in scoped custody, not the public SPINE-BOM or diagnostic logs. Retrieval metadata and public-key popularity may themselves reveal relationships; disclose only what the accepted discovery policy permits.

<a id="page-642"></a>

## Appendix AZ / confidential-channel acceptance fixtures

<sub>[PDF page 642](wwaa-master-specification-v5.6.1.pdf#page=664) · section key `v54_channel_fixtures`</sub>

These cases specify required behavior; they are not reported results from a running channel implementation.

| Fixture | Adversarial case and required outcome |
| --- | --- |
| CHN-T01 / hidden ML-KEM dependency | Require independence from cyclotomic module lattices, then supply a TLS-only secret or a PSK delivered solely through that same path. Reject the stronger assurance claim before payload release. |
| CHN-T02 / key URI substitution | Return valid-looking bytes under a different key, role, variant or epoch from the signed manifest. Digest and binding checks fail; no session becomes ACTIVE. |
| CHN-T03 / suite downgrade | Alter the offered-suite list, selected suite, peer roles or a component key. Transcript authentication fails even when each isolated signature or KEM output looks valid. |
| CHN-T04 / variant confusion | Present an eFrodo ciphertext length to a standard Frodo profile, or a pc encoding to a non-pc McEliece profile. Fail exact decoding; never infer or silently switch the suite. |
| CHN-T05 / false healing | Expose the current symmetric ratchet state without adding new secret material. The test must not label subsequent deterministic keys recovered or independently secret. |
| CHN-T06 / restore and replay | Restore a snapshot with old nonce state and an unresolved captured payment. Fence the session incarnation; reconcile the same operation without duplicate capture or released cover. |
| CHN-T07 / hostile runtime | Serve modified client code through an untrusted update path while retaining a valid object-key manifest. The independent-confidentiality gate fails; a cryptographic KEM vector alone cannot qualify the endpoint. |
| CHN-T08 / old-wrapper retention | Rewrap an archive key, retaining a captured old wrapper. Record continued historical exposure; do not label old ciphertext quantum-safe or delete unresolved obligations. |

Run malformed-length, failure-timing and resource-exhaustion cases before activation, plus the master's current permission, disclosure, original-operation and migration fixtures. Report actual software/parameter versions, assumptions, input corpus and measured outcomes.

[← Appendix AY — Cryptanalytic evidence and response](appendix-ay-cryptanalytic-evidence-and-response.md) · [Contents](README.md) · [Appendix BA — Signing and device continuity →](appendix-ba-signing-and-device-continuity.md)
