# Appendix S — Financial-research contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix R — Scarcity contracts](appendix-r-scarcity-contracts.md) · [Contents](README.md) · [Appendix T — Labor and physical execution contracts →](appendix-t-labor-and-physical-execution-contracts.md)

<a id="page-571"></a>

## Appendix S.1 / forecast and outcome bindings

<sub>[PDF page 571](wwaa-master-specification-v5.6.1.pdf#page=593) · section key `finance_records`</sub>

**Proposed v5.6.1 application** · [279a / Decide what a receipt can establish](21-cooperative-compute.md#page-279a)

This extension uses existing WWAP envelopes, revisions and operation identities. The sketch is not a complete schema or deployable adapter.

**HYPOTHETICAL FIXTURE / SYNTHETIC IDENTITIES AND CALENDAR**

```
forecast = {
  "profile": "FINANCE-EVAL/1.0", "tenant_id": "demo-tenant",
  "forecast_id": "demo:F-001", "revision": 1,
  "stream_id": "demo:Q1", "sequence": 1, "epoch": "2027Q1",
  "population_digest": "<registered-program-digest>",
  "evaluation_descriptor_digest": "<pre-agreed-evaluation-contract>",
  "epistemic_kind": "probabilistic_forecast",
  "instrument_id": "demo:EQ-A", "benchmark_id": "demo:INDEX-B",
  "as_of": "2027-01-04T21:00:00Z",
  "issued_at": "2027-01-04T21:02:00Z",
  "valid": {"start": "2027-01-05T14:30:00Z",
            "end": "2027-03-31T20:00:00Z"},
  "event": "total_return_minus_benchmark_gt_zero",
  "probability_ppm": 700000,
  "target_digest": "<instrument-window-event-definition>",
  "evaluation_profile_digest": "<binary-brier-v1>",
  "resolution_policy_digest": "<calendar-oracle-corrections>",
  "source_manifest_digest": "<vintages-and-availability>",
  "rights_manifest_digest": "<source-use-and-evaluator-audit-rights>"
}
```

| Bound record | Mandatory contract beyond the sketch |
| --- | --- |
| Profile / quote | Manifest negotiates FINANCE-EVAL/1.0. Quote pins evaluation_descriptor_digest, request, issuer, audience, price and license_digest. It cannot require an unknown generated forecast digest; an existing forecast may also be pinned. |
| Answer / grant | After computation, bind the same descriptor, forecast_digest and exact revision; carry license_digest, grant_id and grant_digest under the accepted contract. forecast_digest covers canonical forecast content, excluding the enclosing answer/receipt. |
| Source / issue / closure | Source manifest binds observation/release/arrival/record times, precision, revisions and transforms. Issue evidence binds salted canonical content, stream coordinate, witness and deadline. Closure binds inventory and openings. |
| Outcome / correction | Bind subject revision, target, population, evaluator, metric/version, data snapshot, resolution evidence, label status, coverage, score and supersedes link. Preserve original and restated labels. |
| Money / action | Use {asset_id, exponent, amount}, with integer-string amount and registry exponent. Outcome contracts and broker orders retain separate authorities, operation IDs and UNKNOWN recovery. |

rights_manifest_digest identifies source-use and evaluator audit-rights evidence; it does not replace the output license or grant. Probability is an integer in [0, 1000000]. Validate temporal, target and population predicates. The synthetic interval uses its fixture calendar and asserts no real exchange data. Domain-separate canonical commitments, authorize openings and never log private preimages. A research receipt supplies no trade mandate.

<a id="page-572"></a>

## Appendix S.2 / refusal, recovery and scoring fixtures

<sub>[PDF page 572](wwaa-master-specification-v5.6.1.pdf#page=594) · section key `finance_fixtures`</sub>

Every result binds the request/operation, profile, subject and evidence checkpoint; a typed failure never grants another capability.

**PROFILE RESULT / ERROR CODES; PIN THE WWAP TRANSPORT MAPPING**

```
FEV_PROFILE_UNSUPPORTED -> reject before acceptance/charge
FEV_ASOF_UNPROVEN       -> no point-in-time assurance claim
FEV_POPULATION_INCOMPLETE -> retain coverage; no complete-score claim
FEV_OPENING_INVALID    -> retain commitment; review under its policy
FEV_LABEL_PENDING      -> pending observation, not success/failure
FEV_ORACLE_DISPUTED    -> pause scoped outcome decision and reconcile
FEV_MANDATE_REQUIRED   -> deny live order; preserve research receipt
# Pending/disputed are nonterminal results, not adverse verdicts.
# Bind evidence refs without exposing private payloads.
```

| Fixture / requirements | Expected behavior |
| --- | --- |
| FEV-F01 / 001-005 | Reject a probability outside range, changed target, late source revision or claimed intraday knowledge supported only by a date. Preserve the original vintage and restatement. |
| FEV-F02 / 005, 010-013 | Exercise split/dividend, delisting, renamed instrument, missing close, calendar/DST boundary and revised oracle data. No silent survivor-only score or shifted cutoff. |
| FEV-F03 / 006-009 | Hide a losing opening, create a late branch and compare inconsistent epoch closures. Incomplete registered coverage cannot be advertised as a complete track record. |
| FEV-F04 / 009, 023 | Opposite forecasts in distinct authorized views are not checkpoint equivocation. Two incompatible roots at the same full coordinate trigger evidence review, not an automatic debit. |
| FEV-F05 / 010-013, 022 | Reproduce Brier means 0.270000 and 0.235833 from the three-event fixture. Pending labels do not shrink the declared denominator into a complete cohort; no Sharpe is inferred. |
| FEV-F06 / 014-017 | Concurrent claims cannot reuse the $20 bonus reserve. Oracle dispute/timeout follows agreed recovery; neither a score correction nor a vendor citation invents a refund or royalty. |
| FEV-F07 / 018-021 | A paper success, paid receipt or high rank cannot submit an order. A revoked thesis triggers review without liquidation. An unknown order retries only through its existing operation. |
| FEV-F08 / 017, 022-024 | Do not publish licensed input or buyer identity when opening an epoch. Cap correlated/self-funded evidence; retain new-publisher uncertainty and validate prospective coverage. |

Ship an executable schema/semantic validator, canonical vectors, point-in-time source adapter, frozen population registry, replayable oracle/scorer and conservation/recovery fixtures. Record unresolved market, licensing, institutional and compensation choices. A domain manifest cannot substitute for these implementations.

[← Appendix R — Scarcity contracts](appendix-r-scarcity-contracts.md) · [Contents](README.md) · [Appendix T — Labor and physical execution contracts →](appendix-t-labor-and-physical-execution-contracts.md)
