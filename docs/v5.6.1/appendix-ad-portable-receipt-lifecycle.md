# Appendix AD — Portable-receipt lifecycle

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AC — Portable execution contracts](appendix-ac-portable-execution-contracts.md) · [Contents](README.md) · [Appendix AE — ZK-PER verification and privacy →](appendix-ae-zk-per-verification-and-privacy.md)

<a id="page-601"></a>

## Appendix AD.1 / epoch and package bindings

<sub>[PDF page 601](wwaa-master-specification-v5.6.1.pdf#page=623) · section key `per_epoch_records`</sub>

**Proposed v5.6.1 application** · [233a / Bound evidence, budgets and price](16-pricing-and-abuse-controls.md#page-233a)

Immutable records reference earlier facts; acknowledgements and later publications never enter the digest they acknowledge.

**SCHEMA SKETCH / TYPED BOUNDS AND CANONICAL BYTES REQUIRED**

```
epoch_manifest = {
  profile: "WWAP-PER/1.0", issuer_authority_id,
  log_namespace, branch_id, epoch_id, source_window,
  covered_stream_position, capture_policy_digest,
  population_policy_digest, cohort_attestation_digest,
  export_terms_digest, metric_policy_digest, witness_policy_digest,
  evaluation_descriptor_digest, source_commitment,
  coverage: {scope, observed_count, gaps, exclusions, unresolved},
  status_as_of, status_policy_digest, key_history_binding
}
epoch_checkpoint = {Appendix_D_checkpoint_fields,
  per_epoch_manifest_digest}
execution_assertion.per_binding = {
  lifecycle_profile: "WWAP-PER/1.0", epoch_manifest_digest,
  epoch_checkpoint_digest, witness_receipt_digests
}
# The qualified assertion signature covers per_binding.
# Package header binds assertion, recipient, terms and operation.
header = {package_id, revision, prior_package_digest,
  original_operation_id, assertion_digest, recipient_key_id,
  recipient_binding_digest, export_terms_digest,
  encryption_profile, recovery_terms_digest, retention_until}
aad = canonical(header)  # excludes ciphertext and output digests
witness_package = {header, encapsulation, ciphertext_digest,
  byte_length, dispatch_authority_id, delivery_signature}
# Signature covers the delivery envelope except itself.
# Retain ciphertext separately under the same authenticated digest.
```

| Associated record | Required binding |
| --- | --- |
| witness_receipt | Checkpoint and prior compared checkpoint; witness authority/key; check type, policy, result, observation time and signature. No claim beyond the checks actually performed. |
| package_ack | Original delivery operation, exact package/ciphertext, recipient or custodian authority, acknowledgement type, performed checks, retention scope and signature. |
| readiness_certificate | Policy and earlier intent; prior due package/recovery coverage; current owner reservations, resource bounds/fences, incidents, as-of/expiry and decision authority. |

Binding order: prior terms and source receipts; source cohort attestation; manifest; issuer-signed checkpoint; required witness receipts; execution assertion; package; acknowledgements. The assertion retains its existing cohort_attestation_digest. Same-epoch sources exclude later assertion/checkpoint hashes; later epochs may record them.

A package header is authenticated associated data before encryption; it cannot include its own future ciphertext digest. Reservations bind the earlier intent, not later readiness/admission. Detached signatures, mutable delivery state and remaining capacity stay outside their own canonical digest. Qualify the PER extension mapping; reject unsupported critical fields. \[[13](references.md#ref-13), [160](references.md#ref-160)\]

<a id="page-602"></a>

## Appendix AD.2 / ordered issue and recovery

<sub>[PDF page 602](wwaa-master-specification-v5.6.1.pdf#page=624) · section key `per_witness_atomicity`</sub>

Each authority commits its own state; remote signing, storage, holder receipt and external settlement remain separate effects.

**OWNER-SCOPED OUTBOX / NO CROSS-ORGANIZATION ATOMICITY**

```
BEGIN  # source authority: original issue operation + request digest
  fence_epoch_and_check_prior_terms(); freeze_declared_source_view()
  persist_cohort_and_manifest(); enqueue_checkpoint_sign(original_key)
COMMIT
# Signer returns exact checkpoint; reconcile UNKNOWN with the same key.
BEGIN  # validate returned signature, coordinate and source bindings
  persist_checkpoint_once(); enqueue_required_witness_checks()
COMMIT
# Only actual required receipts permit assertion/package issue.
# Persist exact signed assertion and ciphertext before dispatching them.
BEGIN
  validate_required_checks_and_export_scope()
  persist_package_once(); enqueue_delivery(original_delivery_key)
COMMIT
# Custodian/holder durably records its own operation and actual checks.
# Lost response -> UNKNOWN; retry/query the same package and operation.
BEGIN  # gateway, separately from the issue/delivery transactions
  verify_prior_due_coverage_and_current_exclusive_reservations()
  fence_readiness(); record_readiness_and_border_admission_once()
  enqueue_service_acceptance(original_service_key)
COMMIT
# New work later creates its own receipts; no future package hash here.
# Existing payouts use their original VOUCH keys regardless of PER state.
```

| Fixture | Required result |
| --- | --- |
| PER-T01 / same-root cycle | A receipt references its containing checkpoint, or AAD includes its ciphertext digest. Reject the cycle; source records precede closure. PER-005. |
| PER-T02 / omission or outage | Late events, skipped contributors or unreachable witnesses retain gaps/UNKNOWN and incident scope. No false completeness, delivery or equivocation finding. PER-003,006,008. |
| PER-T03 / crash and replay | Crash after store write but before ACK; restart on another worker. Reconcile the original operation and exact bytes; no duplicate event or released uncertain hold. PER-010,012,015. |
| PER-T04 / recovery and collusion | Rotate/lose keys, replay a head, collude with a witness or correct a claim. Exercise authorized recovery, current status and appeal; preserve uncertainty and private data. PER-007,008,011,012,016. |
| PER-T05 / exit and missing witness | Offboard the holder; validate a permitted presentation from retained inputs. Missing whole-cohort data permits only supported narrower claims or refusal. PER-002,004,009. |
| PER-T06 / capacity and money | Race three USD 4 / 35 MiB admissions against USD 12 / 100 MiB. At most two succeed; missing due receipts never suspend earned payouts or care. PER-013-015. |

Supply interoperable canonical bytes, signed fixtures, exact state transitions, timeout/restart traces and retention-expiry exercises. These are authoring contracts, not an implemented service or a certified ZK circuit.

[← Appendix AC — Portable execution contracts](appendix-ac-portable-execution-contracts.md) · [Contents](README.md) · [Appendix AE — ZK-PER verification and privacy →](appendix-ae-zk-per-verification-and-privacy.md)
