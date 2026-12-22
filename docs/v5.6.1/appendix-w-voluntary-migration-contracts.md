# Appendix W — Voluntary migration contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix V — Utilization and systemic-risk contracts](appendix-v-utilization-and-systemic-risk-contracts.md) · [Contents](README.md) · [Appendix X — Care delivery contracts →](appendix-x-care-delivery-contracts.md)

<a id="page-582"></a>

## Appendix W.1 / migration and closing records

<sub>[PDF page 582](wwaa-master-specification-v5.6.1.pdf#page=604) · section key `migration_contracts`</sub>

**Proposed v5.6.1 application** · [391a / Keep authority current across a handoff](32-continuous-mesh-and-streets.md#page-391a)

WWAA-MIGRATION/1.0 is a proposed service profile owned by Commerce, using the charter, SPINE evidence and VOUCH funding interfaces.

| Record | Required binding |
| --- | --- |
| migration_case | Tenant/case/revision; parties and actual authority; offered right/resource scope; jurisdiction; existing claims; consent and dispute references; state/version. |
| transfer_terms | Exact rights/instrument, valuation basis/price, prior duties, effective interval, condition list, deadlines, funding/finality, remedies, privacy and exit. |
| legal_effect_observation | Named recorder/observer and predicate; underlying instrument/evidence digests; observed/effective/record times; coverage, conflicts and required confirmations. |
| closing_manifest | Accepted case/terms, consents, evidence, prior resource state, target epoch and earlier funding operations. Excludes its own digest, later activation certificates and payout receipts. |
| migration_activation | Owning authority, closing manifest digest, expected prior state, committed new epoch, outstanding duties, operation identity and signed decision. Financial effects retain VOUCH IDs. |

**ILLUSTRATIVE CLOSING MANIFEST / NO UNIVERSAL LEGAL CERTIFICATE**

```
closing = {
  "profile": "WWAA-MIGRATION/1.0", "case_id": "case:demo",
  "case_revision_digest": "<accepted-case>",
  "accepted_contract": {"kind": "FIXED_QUOTE",
    "quote_digest": "<quote>", "acceptance_digest": "<accept>"},
  "terms_digest": "<instrument-and-conditions>",
  "consent_set_digest": "<required-authorities>",
  "legal_effect_observation_digest": "<qualified-evidence>",
  "resource_state_before": "<expected-head>",
  "target_epoch_id": "epoch:next",
  "funding_binding_digest": "<earlier-escrow-operations>",
  "prior_obligations_digest": "<retained-or-assigned-duties>"
}
# Canonical domain-separated hash/signature; no future receipt digest.
# Cross-authority completion follows each profile's recovery rules.
```

Store proofs and personal records under access/retention policy; public discovery exposes only approved summaries. Unknown instrument, condition or authority semantics fail before activation.

<a id="page-583"></a>

## Appendix W.2 / migration requirements and gates

<sub>[PDF page 583](wwaa-master-specification-v5.6.1.pdf#page=605) · section key `migration_fixtures`</sub>

MIG-001–012 constrain the actual accepted scope and require explicit failure behavior.

| ID | Proposed requirement / decisive fixture |
| --- | --- |
| MIG-001 | A case MUST identify the actual right, authority and jurisdiction. Registration of an outsider's parcel cannot create a lease or payout. |
| MIG-002 | Required parties/consents and competing claims MUST be checked under the adopted instrument profile. Missing required consent blocks activation. |
| MIG-003 | Price, valuation method and prior encumbrances MUST remain distinct. A 100,000 invoice cannot replace the accepted 72,000 transfer price. |
| MIG-004 | Compensation and service fees MUST have actual authorized funding. Missing buyer capital or an exhausted guarantee leaves the obligation unfunded/pending, never paid. |
| MIG-005 | Legal effect, resource state and money MUST have separate authorities and finality. Drop the registrar or bank response and recover the original operation. |
| MIG-006 | Closing MUST bind its exact conditions, expected resource head, consents, funds and prior duties. A changed instrument or stale head conflicts. |
| MIG-007 | Uncertain external effects MUST NOT release or reuse held resources solely on timeout. Test a crash after recording and before payout response. |
| MIG-008 | Allocation MUST conserve each asset and protected liability. The fixture allocates 83,000 exactly; the 10,000 bond cannot also enter the reserve. |
| MIG-009 | Existing earned payables, accepted grants and valid claims MUST survive migration unless an authorized amendment settles or assigns them. |
| MIG-010 | Rate changes and exit MUST follow accepted notice, bounds, privacy and obligation rules. A new constitution cannot silently confiscate vested rights. |
| MIG-011 | Eligibility restrictions MUST identify evidence, scope, decision authority and challenge. A supply-chain association alone cannot impose collective forfeiture. |
| MIG-012 | The pilot MUST report outside options, measured benefit, coverage, shortfalls and exit tests. Simulated legal/financial effects must remain labeled simulations. |

Run the closing fixture twice with one idempotency key, then replay with a changed price: one effect and one conflict. A separately recorded correction or refund must conserve the original funding lineage.

<a id="page-584"></a>

## Appendix W.3 / closing across independent owners

<sub>[PDF page 584](wwaa-master-specification-v5.6.1.pdf#page=606) · section key `migration_workflow`</sub>

The same accepted closing manifest connects rights and money without inventing a global transaction.

<a id="figure-27"></a>

**[View figure in the PDF](wwaa-master-specification-v5.6.1.pdf#page=606)** · Figure 27. Evidence and funding precede activation. The manifest links independent local decisions; it does not guarantee legal effect, payment finality or physical handover by itself.

**Text in the figure**

- Rights and consent
- Actual instrument and scope Parties, duties and evidence
- Funding authority
- Exact asset and protected funds Provider state and conditions
- Closing manifest / qualified conditions
- Pinned terms and prior state Durable intent; preserve uncertainty
- Resource authority
- Fenced activation Rights, epoch and prior duties
- VOUCH authority
- Finite allocation and settlement Original operations and recovery
- Unknown effects retain reservations; no implied global atomicity.

| Failure point | Required recovery |
| --- | --- |
| Before required legal effect | Keep the resource inactive. Apply accepted cancellation/release rules only when affected effects are known absent or duties are discharged. |
| External recording or funding response lost | Retain the original operation and uncertainty; reconcile the actual provider. Never create a second transfer or reuse a still-encumbered hold. |
| Activation committed; payout unresolved | Preserve the new state and the linked financial liability. Recover/compensate under the actual contract instead of pretending the legal transition rolled back. |

The pilot may use one database for its own records. External legal, banking and custody observations still have their declared evidence limits. An export or replacement coordinator must retain the decision history, source versions, pending duties and exact original operations.

[← Appendix V — Utilization and systemic-risk contracts](appendix-v-utilization-and-systemic-risk-contracts.md) · [Contents](README.md) · [Appendix X — Care delivery contracts →](appendix-x-care-delivery-contracts.md)
