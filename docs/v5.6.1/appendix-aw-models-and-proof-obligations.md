# Appendix AW — Models and proof obligations

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix AV — Workflow contracts and website brief](appendix-av-workflow-contracts-and-website-brief.md) · [Contents](README.md) · [Appendix AX — Integrated v5.3 assurance →](appendix-ax-integrated-v5-3-assurance.md)

<a id="page-637"></a>

## Appendix AW.1 / model and qualification records

<sub>[PDF page 637](wwaa-master-specification-v5.6.1.pdf#page=659) · section key `pq_models_records`</sub>

**Proposed v5.6.1 application** · [475a / What assurance survives composition?](37-mathematical-models-and-verification.md#page-475a)

Bind models to earlier accepted policy and actual resources; bind later proof and test reports to the exact frozen statements they evaluate.

**PROPOSED RECORD GROUPS / NOT A SECOND MONEY OR AUTHORITY PLANE**

```
model_profile = {model_id, version, purpose, owner_id,
  accepted_policy_digest, variable_units_and_domains,
  asset_registry_ref, graph_orientation_and_budget_rule,
  population_and_observation_scope, uncertainty_policy,
  arithmetic_rounding_and_overflow_policy, effective_interval}
model_input = {model_profile_digest, snapshot_id,
  source_evidence_digests, authorized_scope,
  allocation_or_claim_ids, original_operation_id}
model_result = {model_input_digest, result_units,
  assumptions, missing_inputs, error_bounds, interpretation}
# A model_result does not authorize a posting or final disposition.

proof_target = {target_id, canonical_statement_digest,
  definitions_digest, transition_relation_digest,
  permitted_assumptions_digest, expected_scope}
qualification_report = {proof_target_digests, model_profile_digest,
  source_commit, toolchain_and_dependency_lock_digest,
  verifier_and_crypto_parameter_digests,
  proof_artifact_digest, axiom_report_digest, checker_results,
  refinement_scope, fixture_ids_and_trace_digests,
  workload_and_measurement_basis, counterexamples, limitations,
  reviewer_authority, status}
# Statements/inputs precede results. Reports reference existing artifacts.
# No self-hashing or future-receipt back-reference is required.
```

| Record consumer | Required restriction |
| --- | --- |
| VOUCH / CLEAR / HCE | A result informs an already authorized bounded transition. Exact balances, owner acknowledgements, reservations and original operations remain authoritative. |
| EigenVouch / ROUTE / CLIENT | Present scoped confidence, missing inputs and evidence basis separately from permission, usable cover and empirical quality. |
| CI / research publication | Keep model, proof, refinement and runtime-test statuses separate. A published checksum identifies the artifact; it does not certify its semantics. |

Suggested proof target IDs are exactly those in Chapter 37. A Lean implementation should define the actual protocol state and transitions before stating their preservation theorems; do not substitute axioms asserting the desired properties or publish placeholder `sorry` goals as verified results.

<a id="page-638"></a>

## Appendix AW.2 / mathematical and verification fixtures

<sub>[PDF page 638](wwaa-master-specification-v5.6.1.pdf#page=660) · section key `pq_models_fixtures`</sub>

Use exact arithmetic for conservation and explicit counterexamples for claims that exceed the admitted model.

| Fixture | Required outcome |
| --- | --- |
| MOD-T01 / complexity accounting | For N = 100, count 4,950 pair relationships and 200 chosen adapter instances. Separate query/policy/maintenance/proof costs; counts alone establish no 24.75x total speedup. |
| MOD-T02 / conserved royalty DAG | For the stated DAG and 100-unit input, produce gross receipts 16/30/100 and retained amounts 16/24/60. Retained sum equals funded input. |
| MOD-T03 / invalid weights and cycles | Reject alpha = 2 with W = 0 despite invertibility; reject oversubscribed columns and cyclic provenance. Missing terms hold named unresolved value, not fabricated beneficiaries. |
| MOD-T04 / integer and duplicate paths | Test tiny amounts, rounding ties, shared ancestors and retried utilization events. Enforce one funded pool and the pinned integer allocation rule; no second 28% charge per ancestor. |
| MOD-T05 / Sybil cut and shared cover | A 5-unit root cut caps the single-query flow at 5 despite internal Sybil edges. Two targets cannot use independent score queries to reserve the same 5 units twice. |
| MOD-T06 / recapture and poor newcomer | Return unknown or reduced cost where fees/subsidies are recaptured; preserve distinct empirical-quality signals. A no-root newcomer retains the declared open-entry path. |
| MOD-T07 / exact carrying transfer | A 1,000-unit budget minus 1 fee plus 1 funded allocation closes at 1,000. Collector and other payee each receive 1; replay and protected cover add no money. |
| MOD-T08 / HHI and funding collapse | Vary the observed market denominator, common exchange and hidden flows; expose uncertainty. Stop new unfunded commitments without erasing earned payables or recipient eligibility. |
| MOD-T09 / footprint score | The stated footprint scenario yields 200. An accepted award of 200 against 120 usable cover recovers at most 120; 80 remains outstanding if owed. |
| MOD-T10 / invalid model domain | Exercise zero median, wrong asset, overflow, unsupported fractional exponent and stale group membership. Reject or enter the declared unsupported-input state before effects. |
| MOD-T11 / proof laundering | Change a theorem definition, import an unapproved axiom, leave an unfinished dependency or mismatch implementation parameters. Fail the claimed proof/refinement. |
| MOD-T12 / owner-bound fault trace | Crash during reservation, fork activation, handover and payout; restore stale writers and retry original operations. Preserve the six targets or expose a precise counterexample. |

The examples are arithmetic checks and proposed qualification cases. No document fixture proves the truth of a sensor, an economic incentive, cryptographic hardness, global human independence or the solvency of an unfunded future promise.

[← Appendix AV — Workflow contracts and website brief](appendix-av-workflow-contracts-and-website-brief.md) · [Contents](README.md) · [Appendix AX — Integrated v5.3 assurance →](appendix-ax-integrated-v5-3-assurance.md)
