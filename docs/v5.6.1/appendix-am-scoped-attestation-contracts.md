# Appendix AM — Scoped attestation contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AL — Continuous mesh integration](appendix-al-continuous-mesh-integration.md) · [Contents](README.md) · [Appendix AN — Attestation privacy and admission →](appendix-an-attestation-privacy-and-admission.md)

<a id="page-617"></a>

## Appendix AM.1 / canonical statement and reliance

<sub>[PDF page 617](wwaa-master-specification-v5.6.1.pdf#page=639) · section key `attest_records`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](34-fork-conservation-and-inter-branch-continuity.md#page-438a)

Names below establish cross-profile bindings; a production wire schema must pin canonicalization, bounds and every critical enum.

**PROPOSED RECORD SEAM / ACYCLIC CONTENT ADDRESSES**

```
predicate_policy = {schema, predicate_namespace, predicate_version,
  claim_schema_digest, observation_method_and_evidence_rules,
  issuer_roles_and_thresholds, authority_scope, validity_rules,
  status_policy_digest, liability_terms_digest, fee_policy_digest}
attestation_statement = {profile: "SPINE-ATTEST/1.0", schema_version,
  statement_id, issuer_set, issuer_key_history_refs,
  holder_binding: {method, version, commitment_digest},
  predicate: {namespace, version, parameters}, predicate_policy_digest,
  observation: {method_id, observed_from, observed_until, scope,
    uncertainty, evidence_commitment, authority_evidence_refs},
  evidence_class, evidence_basis, issued_at, valid_from, valid_until,
  status_binding, disclosure_policy_digest, liability_terms_digest}
# attestation_digest = digest(canonical attestation_statement bytes)
# Its preimage excludes signatures and all future offers/receipts.
# A private holder commitment need not be public in a derived proof.
issuer_signature = {attestation_digest, issuer_id, signer_role,
  signing_key_version, proof_profile, signature}
status_update = {attestation_digest, issuer_history_binding, sequence,
  status, effective_at, permitted_reason_or_correction_ref, signature}
edge_policy = {scope, predicate_policy_digest, accepted_issuer_rules,
  alternatives, observation_age_limit, status_policy_digest,
  presentation_profile, disclosure_limits, nullifier_policy_digest,
  required_coverage_policy_digest, fee_policy_digest, review_policy}
reliance_request = {original_operation_id, action_intent_digest,
  accepted_predicate_policy_digest, term_cid, edge_policy_digest,
  evidence_binding: {kind: ATTESTATION | PRESENTATION, digest},
  relying_party_binding, purpose, requested_scope, expires_at}
# PRV owns presentation/proof/nullifier fields and their joins.
# BND owns warranty_offer, coverage_reservation, predicate_use_receipt.
# Later financial records can reference this statement/request;
# the statement never hashes their future ACKs or reservations.
```

**RELIANCE OUTLINE / AUTHENTICITY DOES NOT SUPPLY PERMISSION**

```
policy = resolve_supported_prior_edge_policy(accepted_contract)
require_actual_action_and_disclosure_authority(action_intent, mandate)
evidence = verify_exact_supported_statement_or_presentation(policy)
require_predicate_scope_issuer_authority_and_observation_age(evidence)
require_accepted_current_status_or_explicit_bounded_unknown_policy()
require_qualified_privacy_profile_if_requested(policy)
cover = obtain_actual_required_coverage_through_VOUCH(policy, operation)
if not cover.ready: return pending_or_decline_without_relying_effect()
# Owner serializes nullifier/quota admission if this policy requires it.
# Owner records deduped reliance and charges only accepted use events.
# Resume original operation after uncertainty; never mint new authority.
```

Optional fields are typed absent values under the selected schema; unknown critical fields are rejected, not stripped. No unversioned wildcard grants an issuer all predicate authority. Evidence objects retain rights and size/retention bounds; commitments are not automatically confidential. Financial assets and reserves retain the existing VOUCH registry and integer accounting. No inferred KNC conversion or unbounded indemnity is created.

<a id="page-618"></a>

## Appendix AM.2 / decisive attestation fixtures

<sub>[PDF page 618](wwaa-master-specification-v5.6.1.pdf#page=640) · section key `attest_fixtures`</sub>

These acceptance fixtures test proposed contracts and boundaries; this document does not report a passing implementation.

| Fixture | Required outcome |
| --- | --- |
| ATT-T01 / credential class | A human, guild or vendor badge requests lower base fees, consensus weight, routing priority or collateral waiver. Deny that inferred privilege; preserve ordinary authenticated access. ATT-001-004,016. |
| ATT-T02 / claim inflation | A presence-at-event credential is presented as professional competence or future honesty. Reject the predicate mismatch; show exact observed scope and uncertainty. ATT-005,007-009,021. |
| ATT-T03 / signer multiplicity | Eight keys under one controller satisfy a nominal eight-signature threshold. Verify signatures but do not label eight independent observers or eight people without evidence. ATT-006,023. |
| ATT-T04 / authority confusion | A valid issuer signs an out-of-jurisdiction license, or a model promotes its statement into authority. Reject the missing authority/predicate relation and unauthorized State/action effect. ATT-003-008,011. |
| ATT-T05 / temporal rewrite | Mutate original claim bytes, backdate a correction or treat expiry as erasing open coverage. Preserve signed history, reject rollback and evaluate surviving terms separately. ATT-007,009-010,013. |
| ATT-T06 / custody claim | Import ciphertext without keys, missing status material or an unsupported secret-binding method. Report exact limits; do not claim portable verification, proof generation or reserved indemnity. ATT-011-014,024. |
| ATT-T07 / badge downgrade | A relay strips a required predicate/coverage extension or substitutes a different issuer after acceptance. Reject; require an explicit supported alternative and new authorization. ATT-015-018,024. |
| ATT-T08 / care gate | An eligible vulnerable recipient lacks a human badge while a provider has one. Preserve supported crisis/continuity and assisted review; separately validate provider qualification and actual care delivery. ATT-019,021-022. |
| ATT-T09 / royalty inflation | Retry presentation, display eight signatures, refresh status or cite an unused badge. No extra paid-use event arises; only accepted deduped required predicate use may charge. ATT-020,022. |
| ATT-T10 / joined reliance | A proof belongs to another action/holder or advertised pool funds are already committed. Do not rely without exact qualified bindings and actual required reservation; preserve the original operation on uncertainty. ATT-010,014-015,022-024. |

The fixture corpus must include canonical positive/negative bytes, exact accepted policies, role/key-history evidence, status snapshots, authorized custody/recovery conditions and expected owner transitions. Privacy/nullifier and financial/warranty fixtures remain additional requirements. Two clients accepting the same misleading tooltip is not independent verification of the predicate or of real-world truth.

[← Appendix AL — Continuous mesh integration](appendix-al-continuous-mesh-integration.md) · [Contents](README.md) · [Appendix AN — Attestation privacy and admission →](appendix-an-attestation-privacy-and-admission.md)
