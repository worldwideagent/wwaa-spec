# Appendix AH — Network trust and infrastructure

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AG — Portable receipt integration](appendix-ag-portable-receipt-integration.md) · [Contents](README.md) · [Appendix AI — Client authority and portable state →](appendix-ai-client-authority-and-portable-state.md)

<a id="page-608"></a>

## Appendix AH.1 / authenticated origins and diagnostic views

<sub>[PDF page 608](wwaa-master-specification-v5.6.1.pdf#page=630) · section key `net_records`</sub>

**Proposed v5.6.1 application** · [391a / Keep authority current across a handoff](32-continuous-mesh-and-streets.md#page-391a)

Illustrative record extensions reuse existing authorities; complete schemas and canonical test vectors remain implementation work.

**RECORD SKETCHES / BOUNDED INTEGERS AND DOMAIN-SEPARATED DIGESTS**

```
funding_origin = {
  original_operation_id, allocation_id, issuer_authority_id,
  payer_id, sponsor_id, program_award_id, asset_id, exponent,
  total_amount, source_allocations, unknown_amount,
  permitted_use_digest, status_as_of, correction_reference
}
# Each source allocation has source_id, amount and evidence reference.
# Sum(disjoint source amounts) + unknown_amount == total_amount.

flow_view = {
  observer_policy_digest, evidence_snapshot_digest, graph_snapshot_digest,
  source_scope_digest, root_set_digest, capacity_unit_profile_digest,
  epoch, status_as_of, coverage_manifest_digest, maturity_decay_policy,
  source_caps, edge_caps, original_resource_ids, allocation_scope,
  target_set_digest, allocation_version, flow_cut_witness_digest
}
# Keep cost-derived diagnostics apart from real reservation records.
# All target/path allocations share source and edge caps in this scope.
```

| Record / canonical owner | Additional required bindings |
| --- | --- |
| Funding origin / VOUCH | Exact per-asset allocations, authenticated source authority, correction/reversal state and permitted source disclosure. SUBSIDY_ORIGIN refers here; it is not a bare truth flag. |
| Flow view / EigenVouch | Observer-selected admitted graph, source/edge capacity accounting and explicit unknown coverage. No creation of money, quality, validation rights or guarantee coverage. |
| Discovery response / WWAP-ROUTE | Query/snapshot, origin candidate manifests, ranking/filter/tie profiles, sponsorship, empirical evidence, coverage, status and continuation token. |
| Identity transition / selected identity profile | Stable subject, predecessor, authorized key/role set, sequence, policy/status history and separately authorized recovery. No fresh economic identity by key rotation. |
| Infrastructure tariff / VOUCH + service owner | Accepted service/metering event, unique operation, price/cap/path budget, recipients, funding, failure/refund terms and existing reservation references. |

Each monetary effect retains one VOUCH owner; its service, identity, graph and rights authorities remain distinct. An aggregate graph must never release or reassign real escrow. Where multiple authorities coordinate, preserve original operations and UNKNOWN recovery rather than claiming global SQL atomicity.

<a id="page-609"></a>

## Appendix AH.2 / network hardening acceptance fixtures

<sub>[PDF page 609](wwaa-master-specification-v5.6.1.pdf#page=631) · section key `net_fixtures`</sub>

These are proposed adversarial fixtures, not evidence that the implementation or economy already passes.

| Fixture | Required result |
| --- | --- |
| NET-T01 / recaptured fee | A Commons transfer with a linked rebate, subsidy or coalition return cannot be labeled wholly irreversible. Unknown control stays unknown; no quality weight follows from expenditure alone. |
| NET-T02 / shared cut | In the 40-unit cut example, Y=25 and Z=15 fit. Concurrent Y=40 and Z=40 fail the shared budget even though separate max-flow solves each return 40. |
| NET-T03 / graph replay | Duplicate event IDs, aliases, cycles, epoch replay, expired evidence and integer overflow add no capacity. A changed snapshot requires a new scoped decision, not silent input substitution. |
| NET-T04 / cover reuse | Already reserved collateral cannot back another obligation or appear as freely transferable cover through a graph. A diagnostic result does not change VOUCH balances. |
| NET-T05 / mixed origin | For a 100-unit operation, sources 40+35 and unknown 25 conserve the amount. Missing origin is not organic; invalid allocation sums and double-counted rebate deductions fail. |
| NET-T06 / discovery omission | A valid signature over biased or truncated results does not establish full-mesh completeness. Sponsorship and unknown coverage remain visible after cache forwarding or local re-ranking. |
| NET-T07 / page substitution | Reject a continuation from a different query, snapshot or ranking policy. Private or unavailable ranking inputs produce an explicit limitation, not a false reproducibility claim. |
| NET-T08 / key recovery | Recovery/rotation rejects stale predecessors and preserves existing obligations/counters. Correlated share custody fails an independence claim; founder keys have no bypass path. |
| NET-T09 / hidden fee path | The USD 10 quote remains capped at USD 10. A fourth relay, duplicate attempt or fabricated BOM edge cannot create another automatic debit. |
| NET-T10 / grant capture | Self-awarded or duplicate infrastructure claims cannot spend an earmark twice. Taper or outage does not seize protected care funds or erase already earned service payables. |

Qualify newcomers and hostile rings with corrupted roots, concealed control, related sponsors, subsidized high-quality work, private records, outages and low-volume economics. Report false positives, exclusion, recall/coverage and operating cost. A disconnected key is not a fraud verdict.

Base assurance remains scoped signed evidence and finite accepted effects. Qualify cost graphs, identity methods and discovery implementations independently.

[← Appendix AG — Portable receipt integration](appendix-ag-portable-receipt-integration.md) · [Contents](README.md) · [Appendix AI — Client authority and portable state →](appendix-ai-client-authority-and-portable-state.md)
