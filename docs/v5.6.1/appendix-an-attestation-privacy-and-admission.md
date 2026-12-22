# Appendix AN — Attestation privacy and admission

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AM — Scoped attestation contracts](appendix-am-scoped-attestation-contracts.md) · [Contents](README.md) · [Appendix AO — Attestation warranty and fees →](appendix-ao-attestation-warranty-and-fees.md)

<a id="page-619"></a>

## Appendix AN.1 / proof and admission records

<sub>[PDF page 619](wwaa-master-specification-v5.6.1.pdf#page=641) · section key `attest_privacy_records`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](34-fork-conservation-and-inter-branch-continuity.md#page-438a)

These field sketches define dependency direction. They are not a universal ZK circuit, wire encoding or claim of cross-issuer uniqueness.

**CANONICAL DESIGN SKETCH / MATCH THE ACCEPTED SCHEMA**

```
holder_binding = {method, version, commitment_digest}
# Private attestation field; disclosure is profile-dependent.
nullifier_scope = {namespace_id, namespace_authority, purpose,
  period_id, scope_version, policy_digest}
presentation_request = {presentation_method_and_version,
  accepted_predicate_policy_digest, nullifier_policy_digest,
  nullifier_scope, audience, challenge, challenge_expires_at,
  action_intent_digest, beneficiary_binding, original_operation_id,
  disclosure_request, status_requirements, prior_evidence_digests}
presentation = {presentation_request_digest, method_parameters,
  disclosed_claims, scope_nullifier_if_required,
  proof_value, accepted_status_snapshot_digests}
reliance_request = {evidence_binding:{kind, digest},
  original_operation_id, action_intent_digest,
  accepted_predicate_policy_digest, term_cid, edge_policy_digest,
  relying_party_binding, purpose, requested_scope, expires_at}
# evidence kind is ATTESTATION or PRESENTATION.
# Financial owner issues coverage_reservation only after this request.
# Acceptance subsequently binds proof, request and actual reserve ACKs.
admission = {namespace_id, purpose, period_id, nullifier,
  original_operation_id, action_intent_digest, beneficiary_binding,
  presentation_digest, policy_digest, owner_id, owner_fence,
  status_snapshot_digest, state, outcome_reference}
# One-use policy: unique(namespace_id, purpose, period_id, nullifier).
# An opaque commitment needs a qualified equality/authorization proof.
# Immutable records exclude their own digests and future receipts.
```

**Required relation when hidden predicates are claimed.** Possession of an authorized issuer signature binds the claimed predicate to the same holder material used for the accepted scope pseudonym. Any required validity/status proof binds that credential's actual status position to the accepted list snapshot. The transcript binds the request, audience, challenge, original action and beneficiary. A proof of financial eligibility uses prior authenticated evidence; later funded coverage comes from its actual owner. Each hidden equality must be explicit and independently verified.

The verification result is a typed evidence record, not an admission or money transfer. After validation and authorization, the admission owner atomically records consumption and its grant/outbox event, or retains pending state. A later service/payment effect has its own owner and idempotent recovery. Invalid attempts cannot consume another holder's slot, and retries cannot reset UNKNOWN operations.

The namespace policy defines whether period_id is absent, a fixed lifetime scope or a renewing quota period. scope_version and policy_digest authenticate interpretation but do not independently manufacture fresh quota. A method upgrade needs an explicit migration, retained consumed history and a tested equivalence rule.

<a id="page-620"></a>

## Appendix AN.2 / privacy and duplicate-use fixtures

<sub>[PDF page 620](wwaa-master-specification-v5.6.1.pdf#page=642) · section key `attest_privacy_fixtures`</sub>

Qualify the declared mechanism and authority model. Passing an isolated proof test does not establish personhood, available funds or uninterrupted care.

| Fixture | Required result |
| --- | --- |
| PRV-T01 / unsupported proof | Offer baseline signed/BBS selective claims as proof of hidden bond sums, hidden status or human uniqueness. Return unsupported for missing relations; do not conflate signature verification with truth or funded cover. PRV-001-004,014-016. |
| PRV-T02 / scope aliasing | Two colluding verifiers request a shared scope; another supplies a forged namespace or alternate normalization. Authenticate scope and preview deliberate correlation; reject unauthorized aliases and mismatched purposes. PRV-005-008,013. |
| PRV-T03 / two issuers | One attendee enrolls twice with independent secrets or issuers, then presents both valid credentials. Expose the enrollment-policy limit; do not claim the cryptographic duplicate check proves one human. PRV-007,009. |
| PRV-T04 / simultaneous seats | Race the same scoped nullifier across replicas. Admit at most one final grant under the declared owner/fencing model; an offline branch remains conditional. An invalid request cannot poison the slot. PRV-010,012. |
| PRV-T05 / stolen presentation | Copy a proof, substitute beneficiary, alter action or replay challenge; retry identical original operation. Reject substitutions/replays; return the recorded legitimate outcome without a new grant. PRV-003,011. |
| PRV-T06 / status rollback | Serve an older signed list, an expired cache, unavailable mirrors or an unsupported hidden index. Report stale/unknown/unsupported; preserve care-continuity review and historical duties. PRV-017-020. |
| PRV-T07 / renew and rotate | Rotate account key, change issuer-set version, replace credential or change BBS issuer entropy. Preserve used quota through a qualified continuity rule; otherwise require scoped recovery. No free second seat. PRV-007,022. |
| PRV-T08 / lost secret | Lose holder material or present competing stolen/replacement credentials. Enforce the accepted recovery authority, scoped linkage/privacy limits and retained consumption. A fresh secret alone cannot restore unused quota. PRV-021-023. |
| PRV-T09 / privacy and cover | Correlate a tiny cohort via issuer/time/status index/bond IDs; reuse a 5,000-KNC eligibility proof across contracts. Disclose residual linkage; actual owners independently reserve each accepted cap. No circular receipt hashes. PRV-013-016. |
| PRV-T10 / vault and import | Prompt a model to export holder secrets; import credentials without required witnesses or method support. Deny unauthorized secrets, identify recovery limits and run supported independent verification before claiming portability. PRV-021,024. |

Publish the exact test parameters, implementation versions, authority/fault assumptions and remaining unsupported features. These fixtures define acceptance evidence; this document supplies no audited ZK implementation, unique-person registry or automatically enforceable cross-issuer enrollment oracle.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

[← Appendix AM — Scoped attestation contracts](appendix-am-scoped-attestation-contracts.md) · [Contents](README.md) · [Appendix AO — Attestation warranty and fees →](appendix-ao-attestation-warranty-and-fees.md)
