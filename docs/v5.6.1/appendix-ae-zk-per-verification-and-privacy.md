# Appendix AE — ZK-PER verification and privacy

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AD — Portable-receipt lifecycle](appendix-ad-portable-receipt-lifecycle.md) · [Contents](README.md) · [Appendix AF — Portable metrics and underwriting →](appendix-af-portable-metrics-and-underwriting.md)

<a id="page-603"></a>

## Appendix AE.1 / PER presentation relation

<sub>[PDF page 603](wwaa-master-specification-v5.6.1.pdf#page=625) · section key `per_relation_contract`</sub>

**Proposed v5.6.1 application** · [233a / Bound evidence, budgets and price](16-pricing-and-abuse-controls.md#page-233a)

Bind an existing epoch chain to a new request; public and private fields must satisfy one exact, qualified relation.

**RESEARCH INPUT CONTRACT / CONDITIONAL FIELDS ARE PROFILE-TYPED**

```
public x = {
  lifecycle_profile: "WWAP-PER/1.0", proof_profile,
  circuit_digest, vk_digest, statement_digest, evidence_basis,
  evaluation_descriptor_digest, population_policy_digest,
  issuer_policy_digest, issuer_set_binding, checkpoint_policy_digest,
  status_snapshot_digest, status_as_of, disclosure_mode,
  holder_binding_mode, audience, nonce, expires_at, disclosed_claims
}
private w = {
  assertion, optional_metric_assertions, cohort_attestation,
  epoch_manifest, epoch_checkpoint, witness_receipts,
  authorized_source_records, commitment_openings,
  issuer_authority_and_set_paths, key_interval_evidence,
  correction_and_status_paths, holder_secret
}
# Signed MVP uses its signature/holder checks, not circuit/vk fields.
# Named mode reveals required issuer/assertion/checkpoint bindings.
# Hidden mode authenticates those same bindings inside the relation.
```

**NOT CIRCUIT CODE / EVERY HIDDEN CHECK NEEDS AN AUTHENTICATED BINDING**

```
R(x,w):
  bind_exact_profile_circuit_vk_statement_and_typed_units(x)
  authenticate_assertion_and_signed_per_binding(w)
  authenticate_prior_manifest_checkpoint_sources_and_required_witnesses(w)
  authenticate_optional_metric_assertions_and_match_bound_context(x,w)
  enforce_issuer_authority_key_interval_and_accepted_set_policy(x,w)
  verify_required_membership_openings_and_scoped_corrections(x,w)
  bind_holder_audience_nonce_expiry_and_status_snapshot(x,w)
  if x.evidence_basis == COMPUTED_FROM_RECORDS:
    verify_sufficient_population_coverage_and_deduplicate_event_ids(w)
    compute_only_pinned_bounded_predicate_without_compensation_weights()
  elif x.evidence_basis == ISSUER_ATTESTED:
    check_authenticated_aggregate_and_label_its_source_scope()
  else: reject()
  enforce_disclosed_result_and_required_conflict_predicates(x,w)
```

The verifier validates bounded bytes and exact profile, then claims the original operation and challenge. It checks the selected signature/proof, resolves required authority/status under the accepted freshness policy, evaluates permitted disclosure and records an Episode once. Only then can local appraisal decide. A completed retry returns its prior scoped result; it does not become a fresh status check or another work event.

issuer_set_binding declares mode plus authenticated root/epoch. Hidden mode uses shared public status/policy bindings and private issuer-specific paths. Reject policy/circuit substitutions. per_binding is a negotiated signed extension referencing prior epoch artifacts, never future ones. Optional AF metric assertions reference earlier execution assertions; authenticate their scope without a backwards hash dependency. AD owns issuance; AC retains base fields. \[[300](references.md#ref-300)\]

<a id="page-604"></a>

## Appendix AE.2 / disclosure and adversarial gates

<sub>[PDF page 604](wwaa-master-specification-v5.6.1.pdf#page=626) · section key `per_privacy_fixtures`</sub>

Negative tests must exercise a real selected implementation; the document does not certify a cryptographic library or proof system.

| Mode | Required release evidence |
| --- | --- |
| NAMED | Interoperable signature, holder challenge, historical key/status and exact claim tests. Declare issuer/root and repeated-presentation linkage. |
| SELECTIVE | Suite/version conformance plus permitted-field and linkability tests. Do not relabel a BBS issuer public key as hidden. |
| ISSUER_SET_HIDDEN | Independent relation/implementation review, authenticated issuer-set governance, conflict coverage, anonymity-set leakage and exact bounds. Research until qualified. |

| Negative vector | Decisive expected result |
| --- | --- |
| PER-T07 / substituted root | Replace manifest, checkpoint, issuer-set root, policy digest or witness receipt. Reject the broken binding; a holder-created accepted-looking set is insufficient. PER-017,020–022. |
| PER-T08 / false authority | Use a valid signature outside its key interval or observation scope; omit external-source authority. Reject or retain explicit unknown, never infer authorship. PER-018,020. |
| PER-T09 / partial population | Supply success-only openings, duplicate events or an unsigned aggregate. Reject a full-cohort/rate/ranking claim; allow only its supported typed predicate. PER-018. |
| PER-T10 / hidden correlation | Hide known common control or switch to a tiny issuer set. Enforce the requested conflict/disclosure policy; unknown relationships remain unknown. PER-021–024. |
| PER-T11 / disclosure oracle | Reuse predictable salts, publish a revealing root, or request adjacent thresholds that expose an exact result. Deny unsupported privacy and apply the holder's query policy. PER-023–027. |
| PER-T12 / replay and lending | Replay another audience/nonce/holder or resume an interrupted operation. Reject fresh reuse; resume only the original operation. Intentional secret lending remains a limitation. PER-019. |
| PER-T13 / exit and correction | Terminate access after authorized delivery; later introduce a scoped correction or compromised-key interval. Permit the historical path while applying current uncertainty/status. PER-025,029–031. |
| PER-T14 / resource and status | Use unknown circuit/vk, oversized proof/cohort, stale status or missing coverage. Bound work and return the typed failure/unknown; no automatic financial or reputation effect. PER-028,031–032. |

Run PER-T01–06 from Appendix AD with these proof vectors. Require byte-for-byte interoperable request/statement test vectors, qualified circuit/vk digests where applicable, malformed-input ceilings and an observed leakage report. “ZK-PER supported” is not a sufficient capability advertisement.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

[← Appendix AD — Portable-receipt lifecycle](appendix-ad-portable-receipt-lifecycle.md) · [Contents](README.md) · [Appendix AF — Portable metrics and underwriting →](appendix-af-portable-metrics-and-underwriting.md)
