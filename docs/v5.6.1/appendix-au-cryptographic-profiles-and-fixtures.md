# Appendix AU — Cryptographic profiles and fixtures

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AT — Fork integration](appendix-at-fork-integration.md) · [Contents](README.md) · [Appendix AV — Workflow contracts and website brief →](appendix-av-workflow-contracts-and-website-brief.md)

<a id="page-631"></a>

## Appendix AU.1 / cryptographic contract records

<sub>[PDF page 631](wwaa-master-specification-v5.6.1.pdf#page=653) · section key `pq_crypto_records`</sub>

**Proposed v5.6.1 application** · [475a / What assurance survives composition?](37-mathematical-models-and-verification.md#page-475a)

These sketches bind existing owners and canonical fields; they are not executable cryptographic code or an adopted DID method.

**ILLUSTRATIVE RECORDS / VERSIONED CANONICAL ENCODING REQUIRED**

```
crypto_suite = {suite_id, version, threat_scope, assurance_class,
  hash_profiles, signature_profiles, kem_kdf_aead_profiles,
  proof_profile_digest, no_ecc_dependency_inventory_digest,
  canonical_encoding_digest, status_policy_digest, resource_limits}
auth_context = {protocol_id, profile_version, suite_id,
  execution_domain_digest, account_id, policy_epoch, authority_id,
  purpose, audience, original_operation_id, nonce,
  validity_and_fence, keyset_commitment, typed_payload_digest}
account_policy_state = {stable_account_anchor, policy_epoch,
  active_policy_root, predecessor_update_digest, recovery_policy_digest,
  accepted_suite_status_policy, unresolved_effects_digest}
session_state = {session_id, incarnation_id, tenant_id, peer_ids,
  role_and_direction, suite_id, authenticated_transcript_digest,
  key_epoch, send_receive_counters, limits, original_mandate_digest}
proof_profile = {profile_id, statement_schema_digest, relation_digest,
  verifier_code_digest, public_input_encoding, transcript_profile,
  field_and_iop_parameters, recursion_dependency_digest,
  classical_quantum_soundness_basis, zero_knowledge_basis, limits}
suite_status_event = {issuer_id, scope, sequence, suite_id, purpose,
  evidence_digest, effective_condition, issued_at, expires_at,
  predecessor_event_digest, authorized_signature_profile}
recovery_intent = {original_operation_id, stable_account_anchor,
  expected_policy_epoch, successor_policy_root, accepted_status_digest,
  recovery_predicate_commitment, preserved_obligations_digest}
# Later owner ACKs bind prior intents; do not create cyclic digests.
# Recovery/rotation does not allocate funds or settle UNKNOWN payments.
```

Define every identifier's namespace, bounded integer or byte representation, null/absent semantics and verification purpose. Reuse the existing FORK-GUARD execution-domain object and VOUCH original-operation identities; do not create a parallel money or authority ledger.

Status statements are evidence from an authorized issuer; each affected owner applies its accepted policy. A valid signature, MAC or proof cannot confer a permission missing from that policy. Never place live secrets, private signing material or reusable seed preimages in these public records.

<a id="page-632"></a>

## Appendix AU.2 / suite and channel fixtures

<sub>[PDF page 632](wwaa-master-specification-v5.6.1.pdf#page=654) · section key `pq_crypto_fixtures_a`</sub>

Each fixture needs reproducible inputs, a pinned implementation and an observed result before it can qualify a deployment.

| Fixture | Required outcome |
| --- | --- |
| CRY-T01 / hidden curve path | Advertise a no-ECC proof but add a KZG commitment, BN254 wrapper, BLS checkpoint, curve credential or classical-only certificate dependency. Reject the stronger assurance claim or mark the explicitly accepted mixed path. CRY-001–003,022,038. |
| CRY-T02 / hash confusion | Swap Keccak-256/SHA3-256, SHAKE output lengths, tree roles or variable-length encodings. Reject mismatched typed digests; old term identifiers remain unchanged. CRY-004–007. |
| CRY-T03 / signature bounds | Exercise the selected SLH/ML parameter sets, pure/prehash modes and malformed lengths. Enforce key/signature sizes before expensive verification and return bounded typed failures. CRY-009–011. |
| CRY-T04 / AND downgrade | Omit or swap one component, reuse a signature with a different keyset, branch, payload, operation or policy epoch. Every variant fails; no availability fallback changes AND to OR. CRY-012–014. |
| CRY-T05 / snapshot signer | Clone an agent carrying a stateful signing key. Profile admission refuses that authority; a stateless replacement does not duplicate mandate or money budgets. CRY-008,019. |
| CRY-T06 / false key exchange | Attempt to derive confidentiality from a public signed transcript with no secret-establishment step. Reject session establishment; require qualified KEM/PSK, KDF and key confirmation. CRY-015–018. |
| CRY-T07 / rollback channel | Restore old counters/keys, fork two workers, or cross tenant and direction contexts. Reject replay/nonce-state reuse or require fresh incarnation; do not reset business operation IDs. CRY-017–019,021. |
| CRY-T08 / MAC authorship | Either channel participant generates a valid MAC and a proof that it verifies. Do not export this as unique third-party authorship; require the specified independent authentication relation. CRY-020. |

Retain minimal failing vectors without sensitive user payloads. Measure invalid-input resource costs and repeated-attempt behavior, not only correctness for honest signatures. Signature and protocol conformance are distinct from side-channel and supply-chain review.

<a id="page-633"></a>

## Appendix AU.3 / proof, ordering and migration fixtures

<sub>[PDF page 633](wwaa-master-specification-v5.6.1.pdf#page=655) · section key `pq_crypto_fixtures_b`</sub>

Cross-owner recovery and preserved obligations are part of cryptographic acceptance, not cleanup after successful verification.

| Fixture | Required outcome |
| --- | --- |
| CRY-T09 / proof omission | Remove a public input, model digest, source authority, transcript domain, recursion check or quantum-soundness premise. Reject the affected guarantee; proof validity cannot establish omitted facts. CRY-022–025. |
| CRY-T10 / policy rollback | Present a valid leaf under an old policy, rotate root without expected epoch, or turn a new root into a second account balance. Reject stale authority and preserve stable identity/history. CRY-026–028. |
| CRY-T11 / sealed-order failure | Release early, withhold keys, alter a ciphertext/order after commitment, or lose the scheduling ACK. Apply explicit finality, liveness and fee rules without duplicate execution. CRY-029–031. |
| CRY-T12 / forged sunset | An unrelated ORIGIN issuer or compromised operational key attempts a global ROTATE_AUTH disablement or replacement. Reject missing precommitted status/recovery authority. CRY-032–035. |
| CRY-T13 / partitioned recovery | Delay status propagation or lose an owner ACK after rotation. Preserve current epoch/fences and pending effects; do not claim instantaneous universal deprecation or retry as a fresh operation. CRY-033–034. |
| CRY-T14 / seed disclosure | Offer a low-entropy seed, reused public preimage, unavailable ZK verifier or seed-derived factors claimed independent. Refuse the unsupported recovery path without exposing the secret or dropping a required factor. CRY-035. |
| CRY-T15 / legacy provenance | Rehash an old receipt after its signature scheme is compromised, or migrate an escrow with pending claims. Preserve the original assurance/time basis and obligations; do not manufacture past authenticity or release cover. CRY-036–038. |
| CRY-T16 / false certification | Supply Lean stubs, AI-generated tests, a laboratory compression ratio or an incomplete dependency inventory as production evidence. Report exact proof/test gaps and measured resource limits. CRY-039–040. |

Run these alongside existing authority, partition, IBC, CARE, PER and SPINE-ATTEST fixtures. Every accepted state change still needs its actual owner; a test of byte-level verification is not a test of money conservation, physical control or care availability.

[← Appendix AT — Fork integration](appendix-at-fork-integration.md) · [Contents](README.md) · [Appendix AV — Workflow contracts and website brief →](appendix-av-workflow-contracts-and-website-brief.md)
