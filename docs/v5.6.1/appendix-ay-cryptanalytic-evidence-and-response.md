# Appendix AY — Cryptanalytic evidence and response

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AX — Integrated v5.3 assurance](appendix-ax-integrated-v5-3-assurance.md) · [Contents](README.md) · [Appendix AZ — Confidential channel contracts →](appendix-az-confidential-channel-contracts.md)

<a id="page-640"></a>

## Appendix AY / evidence records and adversarial review

<sub>[PDF page 640](wwaa-master-specification-v5.6.1.pdf#page=662) · section key `v54_research_fixtures`</sub>

**Proposed v5.6.1 application** · [475a / What assurance survives composition?](37-mathematical-models-and-verification.md#page-475a)

The evidence schema and fixtures connect new research to accepted suite policy without manufacturing an incident or erasing history.

**ILLUSTRATIVE RECORD / CANONICAL ENCODING STILL REQUIRED**

```
CryptanalyticEvidence {
  source_uri, source_revision, observed_at, artifact_digest,
  theorem_id, construction_id, parameter_set, protected_property,
  attacker_model, premises, applicability_status, resource_estimate,
  review_authority, uncertainties, evidence_status
}
# SuitePolicyChange is a distinct owner-authorized operation.
# Evidence does not carry implicit SPEND, ROTATE_AUTH or DELETE rights.
```

| Fixture | Required result |
| --- | --- |
| RCH-T01 / headline upgrade | Supply a social post claiming all ML-DSA keys are broken. Retain it as a claim; no suite change or signing authority follows without the configured review and owner policy. |
| RCH-T02 / wrong asymptotic family | Substitute fixed n=256 and varying rank into a fixed-rank growing-degree statement. Reject the claimed direct parameter equivalence; retain the unresolved applicability task. |
| RCH-T03 / no-leak percentage | Mark five of six boxes unaffected and report 85% safety while the required session KEM is unqualified. Reject the complete confidentiality claim. |
| RCH-T04 / Grover-only budget | Assign collision-critical commitments a preimage-only security budget. Require the correct property, query assumptions and composed lifetime analysis. |
| RCH-T05 / proof-status inflation | Provide a repository URL or successful build for a different statement. Preserve actual evidence status; do not report independent replay or an implemented attack. |
| RCH-T06 / advisory as authority | A signed alert requests immediate global key rotation and cancellation of old escrows. Reject unauthorized effects; run the accepted scoped migration/recovery procedure. |

These are proposed acceptance fixtures, not executed protocol tests. Preserve CIRG and author source dates separately from the time a local authority accepted a particular policy change.

[← Appendix AX — Integrated v5.3 assurance](appendix-ax-integrated-v5-3-assurance.md) · [Contents](README.md) · [Appendix AZ — Confidential channel contracts →](appendix-az-confidential-channel-contracts.md)
