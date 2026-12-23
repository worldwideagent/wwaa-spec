# Appendix K — Compute contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix J — Commons and interoperability contracts](appendix-j-commons-and-interoperability-contracts.md) · [Contents](README.md) · [Appendix L — Origin evidence contracts →](appendix-l-origin-evidence-contracts.md)

<a id="page-535"></a>

## Appendix K.1 / job, quote and result bindings

<sub>[PDF page 535](wwaa-master-specification-v5.6.1.pdf#page=555) · section key `compute_wire`</sub>

**Proposed v5.6.1 application** · [279a / Decide what a receipt can establish](21-cooperative-compute.md#page-279a)

These are proposed field groups and message sketches, not a shipped wire schema or runtime API.

| Object | Required binding |
| --- | --- |
| Job request | Tenant/mesh/principal, stable request key and digest, manifest, permitted payload reference/digest, release policy, sampling, context/output/deadline limits and accepted proof profiles. |
| Quote / acceptance | Job digest, provider and capacity lease, tariff/meter definitions, canonical asset, total exposure cap, expiry, preemption/cancel/retry terms, audience and allocation policy. |
| Chunk / completion | Job/attempt/fence, branch and sequence, token range and prefix digest, cumulative meters, final/partial reason, verification evidence and linked economic operation. |

**ILLUSTRATIVE FIELD GROUPS / PLACEHOLDERS REQUIRE REAL EVIDENCE**

```
job = {
  "profile": "WWAP-COMPUTE/1.0", "job_id": "example-job",
  "request_digest": "<canonical-request-digest>",
  "model_manifest_digest": "<verified-manifest-digest>",
  "release_policy_id": "example:approved-derived-data:v1",
  "max_total": {"asset_id":"fiat:USD", "exponent":6,
                "amount":"1500000"},
  "max_output_tokens": 4096, "deadline": "<UTC deadline>"
}
quote_binding = (request_digest, manifest_digest, provider_id,
                 lease_id, fence, tariff_digest, expires_at)
chunk_binding = (job_id, attempt_id, fence, branch_id, seq,
                 token_start, token_end, prior_prefix_digest,
                 prefix_digest, cumulative_meter_digest)
ack_binding = (job_id, branch_id, seq, prefix_digest)
completion_binding = (quote_digest, chunk_tip_digest,
                      terminal_reason, evidence_digest,
                      billable_event_set_digest, operation_id)
```

Canonicalization and signatures follow the existing envelope conventions. Keep payload references access-controlled; a public digest can itself reveal equality or enable guessing. Transport attempt metadata remains outside the immutable semantic request digest, while changed price, model, input, audience or sampling requires a new authorized contract.

Result verification and settlement are distinct statuses. Tokens marked delivered, paid, attested, audited or adopted express different predicates. Do not collapse them into one verified boolean. The $1.50 cap is an illustrative caller limit, not a quoted market rate.

<a id="page-536"></a>

## Appendix K.2 / additional operational records

<sub>[PDF page 536](wwaa-master-specification-v5.6.1.pdf#page=556) · section key `compute_records`</sub>

Keep the existing asset ledger and SPINE classes; add explicit compute state with scoped keys and bounded retention.

| Record | Key and invariant |
| --- | --- |
| Manifest / release | Immutable digest plus issuer/policy revision; selected model artifacts and allowed recipients. No fabricated capability hash. |
| Job / request journal | Tenant, mesh, principal and request key uniquely bind one digest; job-wide deadline and total exposure span all attempts. |
| Lease / attempt | Provider/resource, job/attempt ID, fencing epoch, capacity and expiry. A worker rejects stale epochs; a timeout does not prove work stopped. |
| Chunk / branch | Job, branch and sequence are unique; token ranges and prefix digests form one authorized contiguous stream. Do not concatenate divergent attempts. |
| Meter / allocation event | Unique logical billable interval with tariff/asset and cumulative quantity; links to the authoritative hold, capture and beneficiary allocation. |
| Verification / terminal event | Exact evidence, sampled positions, verifier/policy revision, thresholds and decision; signed stop/final boundary and reconciliation status. |

**TRANSACTION SKETCH / NOT COMPLETE DDL OR EXECUTABLE IMPLEMENTATION**

```
BEGIN
  claim_scoped_key_and_check_digest_before_cache()
  lock_job_budget_and_affected_local_rows_in_order()
  require_current_attempt_fence_and_contiguous_meter()
  reject_duplicate_or_overlapping_billable_interval()
  require_total_exposure_within_accepted_cap()
  append_balanced_postings_and_immutable_meter_event()
  update_fenced_projection_and_append_outbox_event()
COMMIT
# Remote leases, execution and rail calls use stable operation keys.
# Reconcile provider state; no cross-machine SQL atomicity is implied.
```

Scope foreign keys through tenant/job/asset and the existing account registry. Store large tensors and encrypted payloads in bounded artifact storage with authenticated references, not unbounded waiter arrays. Capacity reservations, cash holds and evidence retention each need their own expiry and recovery rules.

The minimum schema change is operational, not a sixth SPINE class or a second monetary truth. Admission still appends Episodes; privileged promotion and origin claims use the established authorities. A meter event may not allocate more than the one accepted charge.

<a id="page-537"></a>

## Appendix K.3 / illustrative local-first configuration

<sub>[PDF page 537](wwaa-master-specification-v5.6.1.pdf#page=557) · section key `compute_config`</sub>

Configuration expresses policy; an adapter must prove it can enforce each enabled feature.

**PROPOSED TOML / NOT A DROP-IN CONFIGURATION FOR CURRENT RUNTIMES**

```
[compute_coop]
mode = "local-only"                 # proposed profile vocabulary
runtime_adapter = "configured-local-runtime"
served_manifest_digests = []        # populate from verified artifacts
private_spine_escalation = "deny"
egress_policy = "sealed-local-only"
enable_minions = false
enable_disco = false
enable_pipeline = false

[compute_coop.provider]
enabled = false
idle_only = true
max_concurrent_jobs = 1
max_power_watts = 280               # example, device support required
on_unenforceable_power_limit = "reject"
preemption_class = "best-effort-checkpoint-cancel"

[compute_coop.consumer]
max_total = {asset_id="fiat:USD", exponent=6, amount="1500000"}
remote_proof_profiles = []          # none approved by default
decomposition_execution = "validated-plan-only"
cache_scope = "tenant-and-release-policy"
```

| Release gate | Evidence required |
| --- | --- |
| Local / one worker | Runtime/model conformance, no-egress checks, owner preemption, exact replay, meter bounds and restart recovery. |
| Remote paid / audited | Approved release and recipient policy, finite lease and hold behavior, independent proof calibration, cancellation/UNKNOWN recovery and cost accounting. |
| Speculative / pipeline | Tokenizer/sampler equivalence, state-transfer integrity, cross-device tolerances, constrained network benchmarks and failure of every shard/validator boundary. |

The 280 W and $1.50 values are example limits, not measured capacity or cost. Keep source manifests, caches, logs and verifier access inside their approved boundaries. Enable a feature only after the selected adapter and provider satisfy its release gate.

[← Appendix J — Commons and interoperability contracts](appendix-j-commons-and-interoperability-contracts.md) · [Contents](README.md) · [Appendix L — Origin evidence contracts →](appendix-l-origin-evidence-contracts.md)
