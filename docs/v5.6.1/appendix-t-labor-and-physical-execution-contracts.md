# Appendix T — Labor and physical execution contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix S — Financial-research contracts](appendix-s-financial-research-contracts.md) · [Contents](README.md) · [Appendix U — Stewardship and resource contracts →](appendix-u-stewardship-and-resource-contracts.md)

<a id="page-573"></a>

## Appendix T.1 / work, state and usage bindings

<sub>[PDF page 573](wwaa-master-specification-v5.6.1.pdf#page=595) · section key `labor_contracts`</sub>

**Proposed v5.6.1 application** · [335a / Protect people and physical custody](27-planetary-stewardship-and-resources.md#page-335a)

Typed records connect physical work to its accepted economics without making one signature prove every state.

| Record | Required immutable bindings |
| --- | --- |
| work_contract | Tenant, task/order, client/performer mandates, site/resource scope, accepted_contract, acceptance/evidence profiles, exact fee, changes, rights and warranty terms. |
| installation_epoch | Asset/component, epoch/revision, parent/replacement links, function/location scope, commissioning evidence, effective interval and owning authority. |
| observation_bundle | Feature/property, procedure, values/units/uncertainty, observed/result/record times and precision, source/controller identities, coverage, sensor/calibration and signed raw-evidence references. |
| utilization_event | Scoped event/obligation key, service and exact units, effective interval, dependency snapshot, state fences, accepted basis/price, payer/funding reference and admissibility decision. |
| warranty / decision | Covered scope, failures/exclusions, secured amount/asset, custodian/guarantor, claims, decision authority, remedy, appeal, original hold and external-operation references. |

**SCHEMATIC BINDING / NO SELF OR FUTURE-RECEIPT DIGESTS**

```
work_use_binding = {
  profile: "WWAP-LABOR/1.0", tenant_id, service_authority_id,
  utilization_event_id, service_event_id, event_digest,
  accepted_contract, usage_policy_digest,
  task_id, installation_epoch_id, component_scope_digest,
  dependency_snapshot_digest, state_revision, state_fence,
  effective_interval, unit_profile_digest, quantity,
  observation_manifest_digest, evidence_policy_digest,
  license_digest, royalty_policy_digest, funding_binding_digest
}
# VOUCH allocation binds work_use_binding_digest, not a future receipt.
# An installed state record never includes its future usage/allocation.
# accepted_contract uses the shared FIXED_QUOTE/AUCTION_AWARD union.
# A skill grant additionally binds grant_id/grant_digest and model scope.
```

Canonicalize each typed payload under a pinned schema and domain separator. Signatures and self-digests are excluded from their own hashed body. Scope all identifiers by tenant/authority; retain exact source bytes and validation evidence under authorized retention. Identity fields name accountable principals, not empirical quality scores.

The work_use_binding is included only for the enabled labor profile. usage_policy_digest qualifies events; royalty_policy_digest allocates finite funding. Schema-defined NONE denotes an inapplicable optional license. Physical capacity_binding, money holds, information scarcity_binding and installed-state snapshots remain distinct objects; source and evaluator permissions may need a separate rights manifest.

<a id="page-574"></a>

## Appendix T.2 / epochs, events and local commits

<sub>[PDF page 574](wwaa-master-specification-v5.6.1.pdf#page=596) · section key `labor_storage`</sub>

This relational sketch preserves immutable history and one fenced active head per declared installation scope.

**SCHEMA SKETCH / COMPLETE CONSTRAINTS AND PRIVILEGES BEFORE USE**

```
CREATE TABLE installed_head (
  tenant_id text, asset_id text, component_scope text,
  epoch_id text NOT NULL, revision bigint NOT NULL,
  state text NOT NULL, fence bigint NOT NULL,
  PRIMARY KEY (tenant_id, asset_id, component_scope)
);
CREATE TABLE installed_event (
  tenant_id text, event_id text, request_digest text NOT NULL,
  asset_id text NOT NULL, component_scope text NOT NULL,
  prior_epoch_id text, next_epoch_id text,
  effective_at timestamptz NOT NULL, recorded_at timestamptz NOT NULL,
  evidence_digest text NOT NULL, decision_digest text NOT NULL,
  PRIMARY KEY (tenant_id, event_id)
);
CREATE TABLE qualified_work_use (
  tenant_id text, obligation_id text, service_event_id text,
  request_digest text NOT NULL, binding_digest text NOT NULL,
  epoch_id text NOT NULL, admission_state text NOT NULL,
  settlement_operation_id text NOT NULL,
  PRIMARY KEY (tenant_id, obligation_id, service_event_id)
);
-- Under one owning authority, lock the current scope head.
-- Validate replay digest, expected revision/fence, interval and evidence.
-- Append transition + close/open typed active edges + update head + outbox.
-- Use the same operation on retry; no payment call inside this transaction.
```

| Additional requirement | Why the sketch is incomplete |
| --- | --- |
| Scope and time | Canonicalize scopes; enforce permitted overlap/cardinality and interval boundaries. One head does not prevent two aliases claiming the same physical component. |
| Referential and access rules | Composite tenant/authority foreign keys, immutable revision tables, state checks, bounded numeric types, roles and controlled posting/transition functions are required. |
| Distributed recovery | The VOUCH owner deduplicates the binding and original operation. UNKNOWN payout or unresolved decision prevents conflicting reuse; a task-worker lease expiry is not proof of no physical effect. |

A late state correction creates a new effective-time event and explicitly recomputes affected eligibility. Do not delete the first decision, double-charge the payer, or infer restoration of a former active head. Pin the PostgreSQL isolation/locking profile and retry semantics. \[[251](references.md#ref-251)\]

<a id="page-575"></a>

## Appendix T.3 / labor conformance fixtures

<sub>[PDF page 575](wwaa-master-specification-v5.6.1.pdf#page=597) · section key `labor_fixtures`</sub>

Retain the proposed inputs, policy versions, expected records and observed result for every enabled profile.

| Fixture / requirements | Required result |
| --- | --- |
| LAB-T01 / LAB-001–003 | One work order produces separate task, installed epoch and optional demonstration records. Changing actor class, employer label or manufacturer badge alone grants no extra authority or quality weight. |
| LAB-T02 / LAB-004–006 | Replay telemetry, substitute a component, share an auditor controller, remove calibration evidence and delay the report. Preserve coverage/uncertainty; no three-signature rule or missing-data shortcut yields physical truth. |
| LAB-T03 / LAB-007–009 | Race replacement against use, partially repair a scope and correct effective time later. Exactly the admitted interval is eligible; old history survives, future duplicate active shares fail and UNKNOWN is not false failure. |
| LAB-T04 / LAB-010–013 | Repeat an event, change its body, split the same work into aliases and advance a clock without new service. One finite funded pool remains conserved; fee/bond disbursement does not mint time-based royalties. |
| LAB-T05 / LAB-014–016 | Trigger a sensor alarm, contest workmanship, file a valid late claim and lose a payout response. Protective action stays separate from reviewed bounded forfeiture; original operations reconcile before reuse. |
| LAB-T06 / LAB-017–020 | Deny capture, training or evaluator release independently. A training manifest cannot assert per-motion causal use; model/revision changes and estimator uncertainty remain visible in the accepted allocation. |
| LAB-T07 / LAB-021–022 | Attempt automatic wage deduction, robot entry without mandate and rejection solely for a repaired/non-factory-signed device. Deny unauthorized effects; assess actual profile evidence without a privileged actor class. |
| LAB-T08 / LAB-023–024 | Crash before/after state commit, outbox delivery, allocation and remote payout; serialize concurrent event admission. Recover exact epochs, finite allocations and unknown liabilities under the declared fault model. |

### Exact example gates

In USD exponent 6: 1,080,000,000 + 120,000,000 = 1,200,000,000; pools 80,000,000 and 48,000,000 allocate 50,000,000 / 30,000,000 and 30,000,000 / 18,000,000. Warranty disposition 70,000,000 + 50,000,000 = 120,000,000. Replaying the first use adds zero; post-replacement use adds zero to the former installer.

Passing arithmetic, schema or state simulations is necessary but does not validate a physical measurement method, attribution estimator, insurance coverage or legal agreement. Declare the observation and institutional qualification evidence separately.

[← Appendix S — Financial-research contracts](appendix-s-financial-research-contracts.md) · [Contents](README.md) · [Appendix U — Stewardship and resource contracts →](appendix-u-stewardship-and-resource-contracts.md)
