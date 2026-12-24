# Appendices A–G — Concrete contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Chapter 39 — Conserved decay and protected commitments](39-conserved-decay-and-protected-commitments.md) · [Contents](README.md) · [Appendix H — Routing implementation →](appendix-h-routing-implementation.md)

<a id="page-514"></a>

## Appendix A / discovery manifest

<sub>[PDF page 514](wwaa-master-specification-v5.6.1.pdf#page=534) · section key `manifest`</sub>

**Proposed v5.6.1 application** · [131a / Who may use the input?](06-information-scarcity-and-supply.md#page-131a)

Illustrative JSON shapes for engineering discussion. Placeholder digests are not valid signatures or conformance vectors.

**LEGACY REFERENCE MANIFEST / NOT A CURRENT PQ ADMISSION**

```
{
  "wwaa_architecture": "5.2-draft-0.1",
  "wire_profile": "wwap-reference-0.2-proposed",
  "issuer": "https://publisher.example/identity",
  "endpoints": {
    "quote": "https://publisher.example/wwap/v1/quotes",
    "consult": "https://publisher.example/wwap/v1/consultations",
    "notifications": "https://publisher.example/wwap/v1/notifications",
    "proof_policy": "https://publisher.example/policies/rails",
    "route": "https://publisher.example/wwap/v1/route/interest"
  },
  "profiles": ["signed-assertion-v1", "sql-clearing-v1",
    "bounded-quotes-v1", "colored-checkpoint-v1", "prefix-route-v0",
    "WWAP-RIGHTS/1.0", "WWAA-ECONOMICS/1.1"],
  "rights_discovery": {
    "profile": "WWAP-RIGHTS/1.0",
    "rights_catalog_uri": "https://publisher.example/rights",
    "catalog_digest": "sha256:<catalog>", "catalog_revision": 7
  },
  "supported_rails": [
    {"rail_id": "mesh-quota", "asset_id": "quota:rd:credit",
     "exponent": 3, "proof_policy": "internal-authority-v1"},
    {"rail_id": "usd-prepaid", "asset_id": "fiat:USD",
     "exponent": 6, "proof_policy": "funded-balance-v1"}
  ],
  "pricing_policy_digest": "sha256:<computed>",
  "keyset_uri": "https://publisher.example/keys",
  "checkpoint_uri": "https://publisher.example/checkpoints/current"
}
```

### Discovery validation

Authenticate the origin and its authorized issuer before trusting keys. Validate endpoint origin policy, redirects, supported profiles, expiry and cache rules. A manifest cannot grant itself new rights by advertising a powerful scope or a different signer.

The standardization work includes JSON schemas, extension negotiation, supported major versions, canonical digest rules and registration of any public namespace. Use explicit refusal when a required profile is unsupported. A receiving agent must not downgrade a required proof or licensing condition merely to complete a task.

The reference envelope remains proposed and versioned. Declare only implemented profiles; required unknown semantics fail before acceptance. LABOR, ECOLOGY, SYSTEMIC and MIGRATION are optional roles under the economic charter, with distinct domain and authority gates in Appendices T–W. CARE/ELIGIBILITY/CONTINUITY require explicit capability negotiation; this knowledge-only example does not advertise them. ENCLAVE/BORDER/EXECUTION-ATTESTATION/PER require negotiation; parsing a proof does not qualify it or issuer hiding. CLIENT/ARCHIVE/PARTITION/DISPUTE also require explicit supported semantics; this example does not advertise them. SPINE-ATTEST, private presentation and finite warranty profiles qualify separately; this legacy example advertises no PQ assurance. FORK-GUARD/IBC/REALITY-LOCK and branch signature contexts are separately negotiated; this P1 example advertises none of them.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-515"></a>

## Appendix B / bounded quote and acceptance

<sub>[PDF page 515](wwaa-master-specification-v5.6.1.pdf#page=535) · section key `quote_schema`</sub>

**Proposed v5.6.1 application** · [131a / Who may use the input?](06-information-scarcity-and-supply.md#page-131a)

The offer binds money, permissions and quantity. The caller's acceptance supplies its spending ceiling.

**SIGNED OFFER / USD 0.012096**

```
{
  "type": "wwap.quote", "schema_version": "0.2-proposed",
  "quote_id": "qt-demo-01", "caller": "tenant:app-a",
  "request_digest": "sha256:<request>",
  "economic_profile": "WWAA-ECONOMICS/1.1",
  "usage_policy_digest": "sha256:<eligible-service-use>",
  "usage_intent_digest": "sha256:<typed-usage-intent>",
  "rights_profile": "WWAP-RIGHTS/1.0",
  "pricing_policy_digest": "sha256:<policy>",
  "feature_snapshot_digest": "sha256:<snapshot>",
  "license_digest": "sha256:<resolved-exact-terms>",
  "royalty_policy_digest": "sha256:<allocation-rules>",
  "cohort": "APPLICATION_SERVICE",
  "price": {"asset_id": "fiat:USD", "exponent": 6,
            "amount": "12096"},
  "quantity": 1, "reservation_id": "reserve-demo-01",
  "expires_at": "2026-11-20T16:00:15Z",
  "output_limits": {"max_tokens": 1500},
  "rail_profile": "usd-prepaid-v1",
  "refund_policy_digest": "sha256:<refund-rules>",
  "work_challenge": null, "signature": "<protected-JWS>"
}
```

**AUTHENTICATED ACCEPTANCE / MAXIMUM USD 0.013000**

```
{
  "quote_id": "qt-demo-01", "quote_digest": "sha256:<quote>",
  "idempotency_key": "consult-demo-01",
  "request_digest": "sha256:<request>",
  "max_total": {"asset_id": "fiat:USD", "exponent": 6,
                "amount": "13000"},
  "funding_entitlement": "prepaid:app-a"
}
```

Acceptance binds the quote and request. Each owner validates principal, bounds, signature, terms, expiry and its local reservation limits atomically; cross-authority effects follow CORE-09 recovery. Issue the accepted grant under its conditions. Required scarcity_binding/evaluation_descriptor_digest appears only when enabled.

license_digest covers resolved terms. This reservation_id is a quote/usage reservation, not automatically a money, scarcity or service hold. An auction uses its accepted conditional bid and award contract variant. Define signed representations/domain separators; Appendices Q–S supply profile bindings.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-516"></a>

## Appendix C / answer and receipt binding

<sub>[PDF page 516](wwaa-master-specification-v5.6.1.pdf#page=536) · section key `answer_receipt`</sub>

**Proposed v5.6.1 application** · [131a / Who may use the input?](06-information-scarcity-and-supply.md#page-131a)

Two issuers may sign two different facts about one exchange: the answer and its economic treatment.

**PUBLISHER ASSERTION / RESULT CONTENT TRANSPORTED SEPARATELY**

```
{
  "type": "wwap.attested-answer", "schema_version": "0.2-proposed",
  "exchange_id": "consult-demo-01", "audience": "tenant:app-a",
  "issuer": "https://publisher.example/identity",
  "request_digest": "sha256:<request>",
  "accepted_contract": {"kind": "FIXED_QUOTE",
    "quote_digest": "sha256:<quote>",
    "acceptance_digest": "sha256:<acceptance>"},
  "answer_digest": "sha256:<canonical-result-content>",
  "checkpoint_digest": "sha256:<checkpoint>",
  "dependency_manifest_digest": "sha256:<dependencies>",
  "policy_digest": "sha256:<disclosure-policy>",
  "grant_id": "grant-demo-01", "grant_digest": "sha256:<grant>",
  "license_digest": "sha256:<resolved-exact-terms>",
  "royalty_policy_digest": "sha256:<allocation-rules>",
  "receipt_id": "receipt-demo-01",
  "proof_profile": "signed-assertion-v1",
  "expires_at": "2026-11-21T16:00:00Z",
  "signature": "<publisher-protected-JWS>"
}
```

**CLEARING ASSERTION / FUNDING RISK REMAINS IN THE ASSESSMENT**

```
{
  "type": "vouch.receipt", "schema_version": "0.2-proposed",
  "receipt_id": "receipt-demo-01", "revision": 1,
  "issuer": "https://clearing.example/identity",
  "exchange_id": "consult-demo-01", "intent_id": "intent-demo-01",
  "caller": "tenant:app-a", "publisher": "tenant:publisher",
  "accepted_contract": {"kind": "FIXED_QUOTE",
    "quote_digest": "sha256:<quote>",
    "acceptance_digest": "sha256:<acceptance>"},
  "request_digest": "sha256:<request>",
  "answer_digest": "sha256:<canonical-result-content>",
  "grant_id": "grant-demo-01", "grant_digest": "sha256:<grant>",
  "license_digest": "sha256:<resolved-exact-terms>",
  "royalty_policy_digest": "sha256:<allocation-rules>",
  "utilization_event_id": "use-demo-01",
  "utilization_event_digest": "sha256:<eligible-service-unit>",
  "allocation_digest": "sha256:<final-allocation>",
  "rail_profile": "usd-prepaid-v1",
  "asset_id": "fiat:USD", "exponent": 6, "amount": "12096",
  "status": "BOOKED", "finality_basis": "local-funded-balance",
  "funding_assessment_ref": "assessment-demo-01",
  "signature": "<clearing-protected-JWS>"
}
```

Bind the same contract, grant and canonical content; exclude signatures, self-digests and receipt/proof metadata from content. Admitted use precedes work-binding/allocation and receipt. Carrying and bond release have distinct operation types. Money allocation differs from scarcity issuance; freshness differs from grant/retention clocks.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-517"></a>

## Appendix D / checkpoint and branch contract

<sub>[PDF page 517](wwaa-master-specification-v5.6.1.pdf#page=537) · section key `checkpoint_schema`</sub>

**Proposed v5.6.1 application** · [279a / Decide what a receipt can establish](21-cooperative-compute.md#page-279a)

Use one signed logical checkpoint with detached anchor observations and separately authorized branches.

**CHECKPOINT / ISSUER FINALITY IS NOT BLOCKCHAIN FINALITY**

```
{
  "type": "spine.checkpoint", "schema_version": "0.1",
  "issuer": "https://publisher.example/identity",
  "log_namespace": "knowledge-service-main",
  "branch_id": "main", "branch_certificate_ref": "branch-cert-1",
  "epoch": "2026-11-19", "sequence": "482",
  "previous_checkpoint_digest": "sha256:<previous>",
  "hash_suite": "sha256-spine-profile-v1",
  "omniroot": "sha256:<compartment-root>",
  "history_root": "sha256:<append-only-history>",
  "history_size": "19042",
  "compartment_manifest_digest": "sha256:<opaque-manifest>",
  "covered_stream_position": "1042",
  "status": "ISSUED_FINAL",
  "issued_at": "2026-11-19T16:00:00Z",
  "signature": "<authorized-publisher-JWS>"
}
```

| Associated record | Required fields |
| --- | --- |
| Branch certificate | Authority; branch ID; parent checkpoint; allowed writers, scope and budgets; validity; merge rules; revocation. |
| Anchor observation | Checkpoint digest; rail/network; transaction or log reference; inclusion evidence; observed depth/finality; verifier policy. |
| Conflict evidence | Both complete signed statements; logical comparison coordinate; authorized key history; branch policy; verification result. |
| Merge decision | Parent checkpoint set; retained/changed revisions; budget reconciliation; approver; new branch head and outbox events. |

Compare issuer, logical log namespace, authorized branch and continuous sequence. Epoch/schema/hash settings are governed payload, not identity escape hatches. Key rotations are verification history. An authorized migration retains ancestry and cannot silently reset the logical sequence.

The example issuer-final status means the publisher has made a unique final statement at that coordinate. Every external rail still reports its own inclusion and finality state. An unavailable history proof is UNKNOWN, not automatically a mathematical proof of equivocation.

> Crypto scope: legacy remains legacy; Chapters 36/38 govern selected assurance and migration.

<a id="page-518"></a>

## Appendix E / ledger schema sketch

<sub>[PDF page 518](wwaa-master-specification-v5.6.1.pdf#page=538) · section key `ledger_schema`</sub>

**Proposed v5.6.1 application** · [178a / Keep obligations distinct from postings](11-utilization-and-systemic-economics.md#page-178a)

A compact relational core. This sketch is explanatory SQL; production migrations need the controls listed below.

**FOUR-TABLE CORE / TENANT AND ASSET REFERENCES ARE EXPLICIT**

```
CREATE TABLE account (
  tenant uuid, id uuid, asset text, kind text NOT NULL,
  PRIMARY KEY (tenant, id, asset)
);
CREATE TABLE journal_tx (
  tenant uuid, id uuid, principal text NOT NULL,
  op_kind text NOT NULL, idem_key text NOT NULL,
  request_digest bytea NOT NULL, reversal_of uuid,
  committed_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant, id),
  UNIQUE (tenant, principal, op_kind, idem_key),
  FOREIGN KEY (tenant, reversal_of) REFERENCES journal_tx(tenant,id)
);
CREATE TABLE posting (
  tenant uuid, tx uuid, ordinal integer,
  account_id uuid NOT NULL, asset text NOT NULL,
  units numeric(38,0) NOT NULL CHECK (units <> 0),
  PRIMARY KEY (tenant, tx, ordinal),
  FOREIGN KEY (tenant, tx) REFERENCES journal_tx(tenant,id),
  FOREIGN KEY (tenant, account_id, asset)
    REFERENCES account(tenant,id,asset)
);
CREATE TABLE outbox (
  tenant uuid, event_id uuid, tx uuid NOT NULL,
  event_type text NOT NULL, payload jsonb NOT NULL,
  published_at timestamptz,
  PRIMARY KEY (tenant, event_id),
  FOREIGN KEY (tenant, tx) REFERENCES journal_tx(tenant,id)
);
```

A controlled posting procedure and deferred commit-time validator must reject fewer than two postings, per-asset imbalance and inconsistent sign/account conventions. Account funding, balance/hold locking and privilege rules are additional structures; these four tables do not enforce them by themselves.

Revoke direct journal writes from agent roles. Use an append-only application path for journal and posting rows, with linked adjustments. The outbox delivery timestamp is mutable operational metadata, not a financial-history rewrite. Never perform a remote payment inside a SQL transaction that may be retried.

Memory uses separate immutable revision, head, decision, provenance_edge, tenant_clock and memory_event tables. Composite tenant references are equally required there. Enforce expected-head updates and durable events in one transaction; payload blobs are published only after their integrity is verified.

<a id="page-519"></a>

## Appendix E.2 / funded source allocations

<sub>[PDF page 519](wwaa-master-specification-v5.6.1.pdf#page=539) · section key `origin_schema`</sub>

**Proposed v5.6.1 application** · [178a / Keep obligations distinct from postings](11-utilization-and-systemic-economics.md#page-178a)

Extend the existing ledger with immutable funding lots. An origin bucket groups records; it is not an authoritative balance.

**POSTGRESQL SKETCH / SAME TENANT AND ASSET KEYS AS APPENDIX E**

```
CREATE TABLE origin_bucket (
  tenant uuid, id uuid, asset text, origin_key text NOT NULL,
  PRIMARY KEY (tenant,id,asset),
  UNIQUE (tenant,origin_key,asset)
);
CREATE TABLE origin_allocation (
  tenant uuid, id uuid, asset text, bucket_id uuid NOT NULL,
  funding_event_id uuid NOT NULL, ordinal integer NOT NULL,
  source_digest bytea NOT NULL, vintage text NOT NULL,
  terms_digest bytea NOT NULL, funder_ref text NOT NULL,
  suspense_account_id uuid NOT NULL, refund_account_id uuid NOT NULL,
  units numeric(38,0) NOT NULL CHECK (units > 0),
  funding_tx uuid NOT NULL, created_at timestamptz NOT NULL,
  matures_at timestamptz NOT NULL, claim_by timestamptz NOT NULL,
  PRIMARY KEY (tenant,id,asset),
  UNIQUE (tenant,funding_event_id,ordinal,asset),
  CHECK (claim_by >= created_at),
  FOREIGN KEY (tenant,bucket_id,asset)
    REFERENCES origin_bucket(tenant,id,asset),
  FOREIGN KEY (tenant,funding_tx) REFERENCES journal_tx(tenant,id),
  FOREIGN KEY (tenant,suspense_account_id,asset)
    REFERENCES account(tenant,id,asset),
  FOREIGN KEY (tenant,refund_account_id,asset)
    REFERENCES account(tenant,id,asset)
);
-- Ordinary roles cannot rewrite funded lots or posted journals.
-- Signed terms define eligibility, maturity, review and disposition.
-- Adjustment events reference the original lot and journal effect.
```

An allocation records one funded event share, source snapshot, accrual vintage, exact asset, funder/refund destination and frozen terms. Separate contractual royalties from conditional sponsor grants. Normalize source aliases before allocation under a versioned rule; a domain or DOI hash is not a confidential identity or a unique beneficiary.

The controlled posting routine must verify that funding_tx actually moves the exact amount/asset into the designated suspense liability and that all allocations fit within the event's remaining creator pool or grant. A foreign key to any journal transaction cannot prove funding. Lock the event allocation and source-lot state; commit postings, lot, event and outbox together.

Keep original amounts immutable. Derive net entitlement and available, reserved, payable, paid and reversed amounts from journal-linked transitions. A separate locked projection may accelerate these calculations, but cannot supersede the ledger. Retain per-lot claim deadlines and terms even when a UI aggregates several vintages.

<a id="page-520"></a>

## Appendix E.3 / claim cases and slices

<sub>[PDF page 520](wwaa-master-specification-v5.6.1.pdf#page=540) · section key `claim_schema`</sub>

**Proposed v5.6.1 application** · [178a / Keep obligations distinct from postings](11-utilization-and-systemic-economics.md#page-178a)

A claim case contains evidence. Approved slices identify the finite obligations a beneficiary may receive.

**EXPLANATORY SQL / STATE TRANSITIONS REQUIRE A CONTROLLED SERVICE**

```
CREATE TABLE origin_claim (
  tenant uuid, id uuid, asset text, claimant text NOT NULL,
  destination_ref text NOT NULL, binding_digest bytea NOT NULL,
  evidence_digest bytea NOT NULL, submitted_at timestamptz NOT NULL,
  review_ends_at timestamptz NOT NULL, state text NOT NULL,
  PRIMARY KEY (tenant,id,asset)
);
CREATE TABLE claim_decision (
  tenant uuid, id uuid, asset text, claim_id uuid NOT NULL,
  authority text NOT NULL, decision_digest bytea NOT NULL,
  decided_at timestamptz NOT NULL,
  PRIMARY KEY (tenant,id,asset),
  FOREIGN KEY (tenant,claim_id,asset)
    REFERENCES origin_claim(tenant,id,asset)
);
CREATE TABLE claim_slice (
  tenant uuid, id uuid, asset text, decision_id uuid NOT NULL,
  allocation_id uuid NOT NULL, beneficiary_ref text NOT NULL,
  units numeric(38,0) NOT NULL CHECK (units > 0),
  reservation_tx uuid NOT NULL,
  PRIMARY KEY (tenant,id,asset),
  UNIQUE (tenant,decision_id,allocation_id,beneficiary_ref,asset),
  FOREIGN KEY (tenant,decision_id,asset)
    REFERENCES claim_decision(tenant,id,asset),
  FOREIGN KEY (tenant,allocation_id,asset)
    REFERENCES origin_allocation(tenant,id,asset),
  FOREIGN KEY (tenant,reservation_tx)
    REFERENCES journal_tx(tenant,id)
);
```

The signed decision binds each beneficiary, destination, allocation, amount, terms version and reason. Evidence includes issuer-bound fresh challenges, historical source/key observations and mandate or sponsor eligibility. Record rejected and superseded decisions as history; later corrections use linked events rather than rewriting approvals.

Claim reservation, approval, expiry, reversal and payout reservation lock the same lot/entitlement state. Across all cases, each beneficiary is capped by its frozen entitlement and total allocations by the lot's unreversed funded value. Move value through disjoint states: suspense, claim-reserved/disputed, beneficiary-payable and payout-in-flight. Never subtract a hold twice.

Durable payout operations retain the same economic identity and provider reference. UNKNOWN outcomes remain reserved. Once a provider idempotency window has elapsed, reconcile existing effects before any permitted retry; do not blindly recreate the payout. Timely claims may finish review after claim_by under their frozen terms. \[[20](references.md#ref-20)\]

<a id="page-521"></a>

## Appendix E.4 / funded knowledge requests

<sub>[PDF page 521](wwaa-master-specification-v5.6.1.pdf#page=541) · section key `rfk_schema`</sub>

**Proposed v5.6.1 application** · [178a / Keep obligations distinct from postings](11-utilization-and-systemic-economics.md#page-178a)

The RFK pool is reserved once; submissions, award decisions and payouts have independent histories.

**RFK CORE / BOUNTY AND TOPIC VECTOR ARE DIFFERENT KINDS OF STATE**

```
CREATE TABLE rfk_solicitation (
  tenant uuid, id uuid, asset text, funder_ref text NOT NULL,
  question_digest bytea NOT NULL, topic_prefix text NOT NULL,
  terms_digest bytea NOT NULL, criteria_digest bytea NOT NULL,
  pool_account_id uuid NOT NULL, refund_account_id uuid NOT NULL,
  funded_units numeric(38,0) NOT NULL CHECK (funded_units > 0),
  funding_tx uuid NOT NULL, closes_at timestamptz NOT NULL,
  state text NOT NULL, PRIMARY KEY (tenant,id,asset),
  UNIQUE (tenant,pool_account_id,asset),
  FOREIGN KEY (tenant,pool_account_id,asset)
    REFERENCES account(tenant,id,asset),
  FOREIGN KEY (tenant,refund_account_id,asset)
    REFERENCES account(tenant,id,asset),
  FOREIGN KEY (tenant,funding_tx) REFERENCES journal_tx(tenant,id)
);
-- DRAFTs need no funded row and cannot be advertised as funded.
-- OPEN allocates funding once under a stable operation key.
-- The dedicated pool and exact credit are verified atomically.
-- Optional topic vectors carry model/metric/dimension/version metadata.
```

| Related record | Required binding / guard |
| --- | --- |
| Submission | Solicitation, submitter, immutable Episode/result digest, rights, evidence and received time. Intake does not promote knowledge or award money. |
| Award / milestone | Solicitation and submission, beneficiary, amount/asset, acceptance decision, terms, stable operation key and journal transition. Concurrent awards share the same locked pool. |
| Payout operation | Award, exact destination instruction, provider reference, idempotency lifetime and observed outcome. Unknown or contested value stays reserved. |
| Closure / refund | Release only eligible uncommitted pool under original terms. One paid award does not close unrelated pending awards; record the final pool disposition. |

A funded posting cannot back multiple RFK promises: dedicate the pool account to one solicitation and atomically allocate its funding once. For commissioned work, reserve the award before promising payment. An open prize accepts non-awarded submissions only under disclosed rules. Publish evaluation, reuse, partial-award, fee and appeal terms. Award approval and SPINE promotion remain separate.

Release fixtures: simultaneous full-pool awards, partial milestones, duplicate submissions, changed-body replay, payer reversal, timely claim versus expiry, destination change, payout timeout and late success. Each fixture must preserve asset conservation and leave enough durable evidence for recovery.

<a id="page-522"></a>

## Appendix F / commit and driver algorithms

<sub>[PDF page 522](wwaa-master-specification-v5.6.1.pdf#page=542) · section key `implementation_contract`</sub>

**Proposed v5.6.1 application** · [391a / Keep authority current across a handoff](32-continuous-mesh-and-streets.md#page-391a)

These pseudocode contracts show where authorization, atomicity and remote side effects belong.

**PROMOTION / RETRY THE WHOLE SQL TRANSACTION ON SERIALIZATION FAILURE**

```
def promote(command, identity):
    evaluate_expensive_evidence_outside_transaction(command)
    with authority.serializable_transaction():
        authorize(identity, command.tenant, "promote")
        prior = claim_operation_key(command.key, command.digest)
        if prior.completed: return prior.result
        lock_target_head_and_dependency_closure_status_fences()
        require_expected_head(command.expected_revision)
        recheck_pinned_policy_and_dependency_validity()
        revision = append_approved_revision_and_decision()
        advance_head(revision)
        token = allocate_ordered_tenant_position()
        append_outbox_events(revision, token)
        record_operation_result(revision, token)
    return committed_result(revision, token)
```

**DRIVER / UNSUPPORTED OPERATIONS ARE DECLARED IN CAPABILITIES**

```
class IVouchSettlementDriver:
    def capabilities(self) -> RailCapabilities: ...
    def authorize(self, intent, operation_key) -> Observation: ...
    def capture(self, intent, operation_key) -> Observation: ...
    def status(self, intent) -> Observation: ...
    def refund(self, adjustment, operation_key) -> Observation: ...
    def verify_evidence(self, proof, policy) -> Assessment: ...

# Observation includes ACCEPTED / PENDING / REJECTED / UNKNOWN.
# Assessment separates asset eligibility, funding, finality,
# verifier freshness, reversal exposure and evidence references.
```

The clearing coordinator persists an intent before calling a driver, uses a stable provider operation key, then records the observation and balanced local effects. A crash between provider success and local commit is resolved by status/reconciliation. Verify the same request digest on retries and retain the exact answer for recovery.

Appendix pseudocode omits error handling, role setup and implementation language details intentionally. It specifies transaction boundaries and required invariants; it is not a claim that a tested service or complete repository accompanies this whitepaper.

<a id="page-523"></a>

## Appendix G / conformance and error semantics

<sub>[PDF page 523](wwaa-master-specification-v5.6.1.pdf#page=543) · section key `errors`</sub>

**Proposed v5.6.1 application** · [391a / Keep authority current across a handoff](32-continuous-mesh-and-streets.md#page-391a)

Standard HTTP communicates transport outcome; application codes communicate the specific governance condition.

| HTTP | Application code / use | Required caller behavior |
| --- | --- | --- |
| 200 / 201 | Completed consult / durable created Episode. | Inspect proof, durability and visibility fields separately. |
| 202 | OPERATION_PENDING | Poll the provided status resource; do not repeat billing. |
| 402 | LICENSE_REQUIRED | Evaluate signed quote within accepted profiles and budget. |
| 403 | EPISTEMIC_BOUNDARY_SEALED / GRANT_RESTRICTED | Do not infer permission from payment or retry with broader authority. |
| 403 | LINEAGE_TRUST_INSUFFICIENT | Review incomplete/failed evidence under the requested policy. |
| 409 / 412 | REVISION_CONFLICT / failed If-Match | Fetch current head and prepare a new explicit decision. |
| 409 | PROVENANCE_WITHDRAWN / BRANCH_DIVERGENCE_UNMERGED | Revalidate before the affected action; history may remain readable. |
| 410 | Permanently unavailable resource | Use only where the operation's resource is intentionally unavailable. |
| 429 / 503 | QUOTA_LIMIT / VERIFICATION_UNAVAILABLE | Respect retry guidance; no silent assurance downgrade. |

Use application/problem+json with type, title, status, instance and defined extension fields such as code, operation_id, retryable and evidence_ref. Do not include secret evidence, private wallet links or internal stack traces in a public error. \[[11](references.md#ref-11)\]

Codes 490, 495 and 496 are proposed symbolic outcomes, not registered standard statuses. Use PUBLISHER_QUARANTINED for containment, BREACH_CONFIRMED for an adjudicated case and a separate enforcement record for actual recovery of a bond. \[[9](references.md#ref-9)\]

Minimum conformance: schema validation; supported-profile negotiation; canonical signature vectors; explicit tenant/operation rights; durable deduplication; query visibility semantics; notification replay; balanced accounting where clearing is enabled; immutable accepted quotes; branch and rail-policy validation where v3.1 profiles are enabled.

[← Chapter 39 — Conserved decay and protected commitments](39-conserved-decay-and-protected-commitments.md) · [Contents](README.md) · [Appendix H — Routing implementation →](appendix-h-routing-implementation.md)
