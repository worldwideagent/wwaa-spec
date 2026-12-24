# Appendix AF — Portable metrics and underwriting

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AE — ZK-PER verification and privacy](appendix-ae-zk-per-verification-and-privacy.md) · [Contents](README.md) · [Appendix AG — Portable receipt integration →](appendix-ag-portable-receipt-integration.md)

<a id="page-605"></a>

## Appendix AF.1 / metric policy and assertion records

<sub>[PDF page 605](wwaa-master-specification-v5.6.1.pdf#page=627) · section key `per_metric_records`</sub>

**Proposed v5.6.1 application** · [233a / Bound evidence, budgets and price](16-pricing-and-abuse-controls.md#page-233a)

Each portable statistic binds an earlier population and evidence basis; a later proof only presents that defined relation.

**ILLUSTRATIVE RECORD SHAPES / NO UNIVERSAL metric=utility FLAG**

```
metric_policy = {
  policy_id, revision, metric_kind, unit_profile_digest,
  population_policy_digest, numerator_rule_digest,
  denominator_rule_digest, dedup_scope, correction_rule_digest,
  maturity_rule_digest, rounding_rule_digest, attribution_rule_digest
}
metric_assertion = {
  assertion_id, issuer_authority_id, subject_binding,
  metric_policy_digest, population_manifest_digest,
  evaluation_descriptor_digest, status_snapshot_digest, evidence_basis,
  epoch_checkpoint_digests, execution_assertion_digests,
  observation_interval, status_as_of, evidence_class,
  coverage_manifest_digest, exclusions_digest, unresolved_digest,
  numerator, denominator, result, asset_registry_digest,
  funding_evidence_digest, correction_snapshot_digest
}
# Use bounded integer/rational types and the exact metric's schema.
# Currency amounts also bind asset_id/exponent; no floating-point money.
# Exclude signatures/self-digests and future presentation hashes.
```

| Predicate class | Additional required semantics |
| --- | --- |
| Economic throughput | Original economic IDs, accepted service and funding class, exact asset, settled/refunded/uncertain states and linked pass-through. |
| Binary SLA / time availability | Distinct population and outcome-unit schemas. Denominators, missing data, weights, timeout and retry treatment cannot be inferred from a percentage. |
| Forfeiture history | Named obligation/claim population, observed sources, maturity, closed/pending states, findings and known gaps. |
| Depth / percentile | Graph type and direction, eligible active nodes/edges, score algorithm, cohort size, ordering, tie rule and sufficient authorized witness scope. |
| Confidence or risk appraisal | Model/version, sampling/dependence assumptions, target population, uncertainty and separate decision authority. No factual status inherited from a valid proof. |

AD records retain their meanings. evaluation_descriptor_digest binds the metric method; population_policy_digest the selection rule; population_manifest_digest the concrete cohort; status_snapshot_digest its as-of correction/status basis. These are distinct references. evidence_basis is COMPUTED_FROM_RECORDS or ISSUER_ATTESTED; evidence_class separately identifies internal observation, external service or independent outcome. Neither guarantees complete inputs.

<a id="page-606"></a>

## Appendix AF.2 / reserve and metric acceptance fixtures

<sub>[PDF page 606](wwaa-master-specification-v5.6.1.pdf#page=628) · section key `per_metric_fixtures`</sub>

Require conserved amounts and bounded claims before a history-dependent decision can authorize a new effect.

**SCOPED UNDERWRITING / REUSE VOUCH RESERVATION AND RECOVERY CONTRACTS**

```
risk_decision = {
  obligation_id, risk_assessment_digest, coverage_terms_digest,
  asset_id, exponent, required_protected_amount, horizon,
  builder_reservation_id, sponsor_reservation_id,
  aggregate_limit_snapshot_digest, admission_fence, decision_authority
}
# Earlier metric assertions inform assessment; they are not collateral.
# Require durable exclusive reservation acknowledgements before
# the protected new obligation is accepted. No global SQL atomicity.
# UNKNOWN: preserve original requests/encumbrances and reconcile.
# Two authorities cannot promise the same sponsor capacity twice.
```

| Fixture | Required result |
| --- | --- |
| PER-T15 / money identity | Settled USD 15m minus USD 0.6m refunds yields USD 14.4m net. Repeated epochs and the USD 4.4m onward distribution add no new customer receipts. |
| PER-T16 / SLA arithmetic | Reject exact 99.994% over 40,000 binary calls. Accept consistent 39,998/40,000 or 39,997/40,000 records under the defined policy. |
| PER-T17 / selected observations | A withheld outage, pending claim or different denominator changes coverage/status. A zero-slash assertion cannot be promoted into zero observed failures. |
| PER-T18 / percentile witness | A local inclusion proof without the required cohort cannot prove rank. Padding, changed selection and ties follow the pinned graph policy and remain disclosed limitations. |
| PER-T19 / sponsor contention | One USD 75k reservation against a USD 100k sponsor pool leaves USD 25k. A second USD 75k request fails or remains pending for its USD 50k shortfall. |
| PER-T20 / influence replay | The same admitted event cannot generate separate full budgets from aliases, repeated presentations, epochs or each ancestor. Role shares conserve the admitted budget. |
| PER-T21 / changed reliance | A corrected source claim changes scoped appraisal; it does not retroactively erase earned wages, release unrelated reserves or authorize an automatic new debit. |

These are proposed conformance fixtures, not production test results. Keep reservation terms immutable and mutable remaining capacity separate. A sponsor withdrawal or timeout must not silently free promised coverage; actual expiry/replacement requires the accepted obligation and recovery rules.

[← Appendix AE — ZK-PER verification and privacy](appendix-ae-zk-per-verification-and-privacy.md) · [Contents](README.md) · [Appendix AG — Portable receipt integration →](appendix-ag-portable-receipt-integration.md)
