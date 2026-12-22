# Appendix U — Stewardship and resource contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix T — Labor and physical execution contracts](appendix-t-labor-and-physical-execution-contracts.md) · [Contents](README.md) · [Appendix V — Utilization and systemic-risk contracts →](appendix-v-utilization-and-systemic-risk-contracts.md)

<a id="page-576"></a>

## Appendix U.1 / records and signed meaning

<sub>[PDF page 576](wwaa-master-specification-v5.6.1.pdf#page=598) · section key `ecology_records`</sub>

**Proposed v5.6.1 application** · [335a / Protect people and physical custody](27-planetary-stewardship-and-resources.md#page-335a)

Reuse suite identities, grants and economic operations while retaining domain-specific quantity and observation semantics.

| Record / authority | Required bindings |
| --- | --- |
| Natural asset / COMMERCE | Issuer/scope, geometry digest and CRS, asset class, rights/consent references, baseline/condition revision, observation/valid/record time and allowed disclosure. |
| Custody covenant / actual grantor | Parties and granted rights, covered boundary/interval, duties, fee/update ceiling, improvements/encumbrances, transfer/default/review and exit terms. |
| Utility claim / COMMERCE + evaluator | Service contract, utilization event/policy, eligible unit/window, observations, baseline/model, uncertainty, decision/revision, beneficiary and finite funding operation. |
| Material lot / quantity authority | Material/form, constituent and bulk quantities, unit registry, dry/wet/assay basis, uncertainty, source/custody, unspent quantity and separate liability references. |
| Transformation / quantity authority | Consumed input slices, output/coproduct/residual/loss quantities, process and calculation point, measurements, allocation basis and immutable event/operation. |
| Bond / VOUCH | Asset/exponent/amount, depositor/entitled beneficiary, duty, allowed releases, coverage/decision authority, liability slices and original provider operation. |

**ILLUSTRATIVE DOMAIN BINDINGS / NO UNIVERSAL EARTH REGISTRY**

```
stewardship_binding = {
  profile: "WWAP-ECOLOGY/1.0", issuer_authority_id,
  scope_id, natural_asset_id, boundary_revision_digest,
  covenant_digest, service_terms_digest, usage_policy_digest,
  measurement_profile_digest,
  baseline_digest, utility_window, funding_binding_digest
}
utility_decision = {
  operation_id, utilization_event_id, stewardship_binding_digest,
  observations_manifest_digest,
  subject_state_digest, evaluation_descriptor_digest, admitted_units,
  decision_kind, uncertainty_digest, supersedes_decision_id
}
# Terms/binding precede observations/decision; the decision precedes
# the VOUCH receipt. No record hashes its future receipt or itself.
```

Usage grants retain canonical license_digest, grant_id, grant_digest and accepted_contract. evaluation_descriptor_digest refers to the accepted generic descriptor containing epistemic_kind, evaluation_profile_digest, target_digest, resolution_policy_digest and population_digest. measurement_profile_digest binds a domain-specific measurement input; it is not an alias for that descriptor. A physical quantity is not a monetary asset, and unreviewed telemetry cannot enter operational State directly.

<a id="page-577"></a>

## Appendix U.2 / quantities, claims and recovery

<sub>[PDF page 577](wwaa-master-specification-v5.6.1.pdf#page=599) · section key `ecology_algorithms`</sub>

These checks describe required semantics. Production SQL must complete privileges, composite keys, numerical bounds and fault recovery.

**LOCAL AUTHORITY SKETCH / COORDINATED MONEY REMAINS SEPARATE**

```
# One quantity authority; immutable transform + fenced live balances.
with serializable_transaction():
  op = claim_operation(scope, key, canonical_request_digest)
  if op.exists: return authorized_status(op)  # never repeat a claim
  lock_input_slices_in_stable_order()
  require_current_custody_and_transform_authority()
  require_exact_compatible_units_and_assay_basis()
  require_each_input_slice_unspent_and_quantity_nonnegative()
  require_all_constituent_balances_with_declared_tolerance()
  require_outputs_residuals_and_loss_account_for_inputs_and_additions()
  consume_input_slices_once(); create_output_slices_once()
  append_transform_event_and_outbox(); commit_operation()

# A recovery decision selects eligible unclaimed constituent slices.
# It does not directly send money or certify another authority's state.
with serializable_transaction():
  lock_eligible_unclaimed_constituent_slices()
  decision = admit_recovery_under_pinned_policy(evidence, cohort, slices)
  reserve_claim_slices_once(decision)
  persist_original_vouch_operation_and_funding_slices(decision)
  append_outbox(decision)
dispatch_authorized_release(decision)  # after durable local intent
if response_lost:
  mark_payment_unknown(); reconcile_original_vouch_operation()
# Corrections append compensating quantity/financial events with
# authority and coverage; committed history is never silently erased.
```

| Constraint | Why the implementation needs it |
| --- | --- |
| Composite identities and anti-reuse | Foreign keys include scope/authority; unique claim slices prevent replay under another lot name or beneficiary. |
| All-input atomicity | A split/merge consumes all agreed input slices and creates all outputs in the same owning-authority transaction, or none. |
| Uncertainty and tolerance | A declared measurement tolerance is not a minting allowance. Report cumulative uncertainty and require review before an unexplained positive constituent balance. |
| Transfer / partition | Use fenced ownership or disjoint delegated slices. Unknown remote effects remain encumbered; local expiry cannot reissue the same material entitlement. |

Default rounding is conservative for releasable quantities and deterministic for money. Keep the complete calculation basis and remainder owner; do not repeatedly round child lots upward. A balance check catches inconsistent claims, not every forged physical sample.

<a id="page-578"></a>

## Appendix U.3 / stewardship acceptance fixtures

<sub>[PDF page 578](wwaa-master-specification-v5.6.1.pdf#page=600) · section key `ecology_fixtures`</sub>

Map each fixture to its owning requirement, expected decision and observable records.

| Fixture / requirements | Expected outcome |
| --- | --- |
| ECO-T01 / 001–005 | Conflicting consent, overlapping access rights, unknown encumbrance or unfunded improvement transfer never becomes an unqualified custody grant. |
| ECO-T02 / 006–010 | A late sensor sample, model restatement, reused image or eDNA detection keeps correct time, provenance and uncertainty; three correlated signatures do not become three independent witnesses. |
| ECO-T03 / 011–012 | The $120,000 program pays $80,000 stewardship + $12,000 measurement and retains $28,000. Date advancement with no admitted service creates no utilization payable. |
| ECO-T04 / 013–014 | Unknown or irreversible recovery cannot be encoded as an infinite debit. An inadmissible use remains refused even when a caller offers a high price. |
| ECO-T05 / 015–017 | Race two transformations spending the same lot slice; only one commits. Reject element/compound, dry/wet and bulk/constituent substitution. |
| ECO-T06 / 018–019 | The 1,000 t/$100,000 fixture admits 980 t/$98,000 once and retains 20 t/$2,000. Wrong assay, repeated output claim and beneficiary reassignment without consent fail. |
| ECO-T07 / 020–021 | At depletion 0, 1/2, 1 the finite factors are 1, 8/5, 4. New estimates affect authorized future offers; unavailable supply is refused before quote. |
| ECO-T08 / 022–024 | A pollution alarm can trigger an authorized local control. Ambiguous source or disputed breach cannot immediately liquidate collateral or an unrelated treasury. |
| ECO-T09 / 025–026 | $50,000 repair funding cannot pay a $75,000 contract without a funded amendment. A completion milestone does not manufacture ecological recovery. |
| ECO-T10 / 027–028 | A missing provenance link remains an evidence gap. Reviewed restrictions are scoped; affiliation alone cannot slash a financier or ban an entire population. |
| ECO-T11 / 029–030 | Crash after quantity commit or release submission resumes the original operation. Restore reproduces quantities, restricted balances, claims and evidence revisions. |

Use synthetic field inputs for deterministic software fixtures and label them as such. Real release also requires qualified sampling, control experiments, independent review and the participating parties' actual authority. Numerical examples do not validate environmental sensors or legal title.

[← Appendix T — Labor and physical execution contracts](appendix-t-labor-and-physical-execution-contracts.md) · [Contents](README.md) · [Appendix V — Utilization and systemic-risk contracts →](appendix-v-utilization-and-systemic-risk-contracts.md)
