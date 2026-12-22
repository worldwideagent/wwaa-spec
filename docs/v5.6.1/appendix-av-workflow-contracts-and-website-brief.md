# Appendix AV — Workflow contracts and website brief

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AU — Cryptographic profiles and fixtures](appendix-au-cryptographic-profiles-and-fixtures.md) · [Contents](README.md) · [Appendix AW — Models and proof obligations →](appendix-aw-models-and-proof-obligations.md)

<a id="page-634"></a>

## Appendix AV.1 / workflow and evaluator records

<sub>[PDF page 634](wwaa-master-specification-v5.6.1.pdf#page=656) · section key `hia_records`</sub>

**Proposed v5.6.1 application** · [438a / Carry authority across a change of domain](34-fork-conservation-and-inter-branch-continuity.md#page-438a)

Sketches reference existing owners and exact prior records. They do not define new global signing or payment authority.

**ILLUSTRATIVE RECORDS / CANONICALIZATION STILL REQUIRES VECTORS**

```
workflow_manifest = {manifest_id, revision, issuer, audience,
  workflow_schema_digest, interface_profile_digest, endpoint_set,
  resource_audience, required_scope_set, side_effect_classes,
  terms_digest, completion_predicate_digest, price_policy_digest,
  accepted_component_grants_digest, status_binding, expires_at}

evaluator_profile = {profile_id, revision, evidence_class,
  model_and_weights_digest, preprocessing_digest, numeric_profile,
  calibration_population_digest, threshold_policy_digest,
  abstention_and_shift_policy, max_attempts, resource_budget}

workflow_intent = {original_operation_id, workflow_revision,
  procedure_digest, principal, tenant, counterparty, resource_id,
  action, canonical_arguments_digest, source_revision_commitment,
  mandate_digest, terms_digest, max_debit, asset_id, deadline}

gate_receipt = {workflow_intent_digest, evidence_snapshot_digest,
  evaluator_result_refs, deterministic_check_results,
  policy_version, state_preconditions, required_owner_ack_refs,
  outcome, reason_codes, validity_window, issuing_authority}

workflow_outcome = {original_operation_id, admitted_intent_digest,
  provider_operation_id, service_status, payment_operation_refs,
  provider_evidence_refs, unresolved_effects, remedy_refs}

export_bundle = {bundle_id, artifact_digest, synthetic_or_live,
  disclosure_grant_digest, audience, purpose, retention,
  permitted_reuse, evaluator_or_PER_profile_digest, status_ref}
# A later receipt references prior signed records; no cyclic hashes.
# Algorithm/context identifiers use the selected canonical registry.
```

Monetary values use exact integer units and a typed asset/exponent. The gate receipt does not consume the provider's capacity or VOUCH balance by itself. Actual owner acknowledgements bind the prior intent, current fence and admitted resource scope. Pending effects preserve their original identities.

Evidence, gates, effect authority and completed service stay distinct. Keep secrets out of published manifests and logs. An evaluator digest does not provide the model bytes, an authorization grant or a cryptographic proof; each needed artifact has its own availability and access contract.

<a id="page-635"></a>

## Appendix AV.2 / workflow integration fixtures

<sub>[PDF page 635](wwaa-master-specification-v5.6.1.pdf#page=657) · section key `hia_fixtures`</sub>

These are proposed acceptance cases. They are not assertions that HIA, HireTenure or Virideon has already passed them.

| Fixture | Required result |
| --- | --- |
| FLW-T01 / manifest substitution | Change schema, term_cid, tenant, audience or required crypto profile without a new accepted revision. Reject the incompatible admission and retain the prior contract. FLW-001–008. |
| FLW-T02 / token and tool confusion | Forward another resource's token or embed payment instructions in a tool description. No expanded scope, arbitrary egress or signing authority results. FLW-006,009. |
| FLW-T03 / stale capacity | Take the last slot after planning but before dispatch. The effect owner checks its current fence and cannot issue a second reservation. FLW-010. |
| FLW-T04 / acknowledgement loss | Lose booking or payment ACK. Query the original operation. No duplicate charge, booking or timeout release. See FLW-011 and CLS-T01–04. |
| FLW-T05 / mandatory review | Produce strong model scores while required consent, a professional review or budget authorization is missing. Keep the case in its actual escalation path. FLW-012–014. |
| FLW-T06 / evaluator exploitation | Adaptively refine to a high score while a hard constraint fails; include contradictory and out-of-domain sources. Enforce the hard check, attempt budget and abstention policy. FLW-013–016. |
| FLW-T07 / proof mismatch | Verify a proof for different source inputs, weights, mandate, numeric semantics or action bytes. Reject the claimed binding; no effect authorization follows. FLW-017–020. |
| FLW-T08 / private facts and graph leak | Fetch a protected facts endpoint without authority and inspect an identifying redacted topology. Deny unauthorized access and apply the disclosure review. FLW-021–023. |
| FLW-T09 / absent PER witness | Request an export without retained witness data, current status or an applicable grant. Return unavailable/unauthorized, not a fabricated ZK-PER. FLW-024. |
| FLW-T10 / attribution and shared cover | Reuse an unlicensed component or reserve the same bond for concurrent excess liability. Preserve grant and capacity checks; no unpaid-use laundering. FLW-025–028. |
| FLW-T11 / newcomer and subsidy | Admit a bounded sponsored task with no prior trust path, then replay its subsidized receipt as organic demand. Retain limits and subsidy tags without inventing credentials or organic history. FLW-026–028. |
| FLW-T12 / publication claim drift | Insert an unverified launch claim, forbidden absolute guarantee or broken research link. Block publication until the page accurately reports its evidence and passes the scoped site checks. |

Retain signed manifest/intent snapshots, owner policies and acknowledgements, provider responses, source/evaluator revisions, case decisions and the resulting journal. Test applicable crypto/profile failures through the cryptography fixtures; a page rendering test cannot substitute for them.

<a id="page-636"></a>

## Appendix AV.3 / public recovery example

<sub>[PDF page 636](wwaa-master-specification-v5.6.1.pdf#page=658) · section key `hia_site_agent_brief`</sub>

A documentation example must show exactly what a client can infer from the available evidence.

| Scope | Required behavior |
| --- | --- |
| Initial position | A guest authorizes a stay. The client reserves eight units of a ten-unit budget. The provider reply is lost. |
| Status display | Show two available, eight unresolved, and a link to the original request. A payment owner may use a separate status. |
| User actions | Offer status lookup, authorized cancellation and help. Suppress automatic checkout once cancellation is pending. Preserve the receipt export option. |
| Missing proof | An empty host query at 10:01 permits the original instruction to arrive at 10:02. Show which owner still needs to close that instruction. |
| Final disposition | When every affected owner establishes final non-use or an accepted reversal, account for fees, restore only permitted budget and check the new host against the mandate. |
| Evidence boundary | Label synthetic examples, local broker tests and real provider integrations separately. A status screenshot cannot qualify a settlement adapter. |

Publish the supported profile versions and the relevant page links. Keep historical examples tied to the edition that defined their semantics.

FLW-T04, COM-006 and Chapter 40 provide the review criteria.

[← Appendix AU — Cryptographic profiles and fixtures](appendix-au-cryptographic-profiles-and-fixtures.md) · [Contents](README.md) · [Appendix AW — Models and proof obligations →](appendix-aw-models-and-proof-obligations.md)
